#include <Arduino.h>
#include <Wire.h>
#include <Audio.h>
#include "engine.h"
#include "synth.h"

using namespace roam;
constexpr uint8_t mux=0x70, leftAddr=0x5A, rightAddr=0x5B;
constexpr int leds[]={2,3,4,5};
constexpr uint8_t touchThreshold=12, releaseThreshold=6;

class Strings : public AudioStream {
public:
    Synth synth;
    Strings(): AudioStream(0,nullptr) {}
    void update() override {
        audio_block_t *b=allocate();
        if(!b) return;
        for(int i=0;i<AUDIO_BLOCK_SAMPLES;i++) b->data[i]=synth.sample();
        transmit(b); release(b);
    }
} strings;
AudioOutputI2S output;
AudioConnection left(strings,0,output,0),right(strings,0,output,1);
AudioControlSGTL5000 codec;

struct Port {
    uint8_t notes[12]={};
    void on(unsigned i,uint8_t n,uint8_t tone) {
        AudioNoInterrupts(); strings.synth.on(i,n,tone); AudioInterrupts();
        notes[i]=n;
        if(usb_configuration) usbMIDI.sendNoteOn(n,92,i+1);
    }
    void off(unsigned i) {
        AudioNoInterrupts(); strings.synth.off(i); AudioInterrupts();
        if(usb_configuration) usbMIDI.sendNoteOff(notes[i],0,i+1);
        notes[i]=0;
    }
} port;
Engine<Port> instrument(port);
bool single=false,fault=false;
bool sendByte(uint8_t a,uint8_t d) {
    Wire1.beginTransmission(a); Wire1.write(d);
    return Wire1.endTransmission()==0;
}
bool reg(uint8_t a,uint8_t r,uint8_t v) {
    Wire1.beginTransmission(a); Wire1.write(r); Wire1.write(v);
    return Wire1.endTransmission()==0;
}
bool readN(uint8_t a,uint8_t r,uint8_t *buf,unsigned n) {
    Wire1.beginTransmission(a); Wire1.write(r);
    if(Wire1.endTransmission(false)!=0 || Wire1.requestFrom(int(a),int(n))!=n) return false;
    for(unsigned i=0;i<n;i++) buf[i]=Wire1.read();
    return true;
}
bool configure(uint8_t a) {
    if(!reg(a,0x80,0x63)) return false;
    delay(3);
    uint8_t val=0;
    if(!readN(a,0x5D,&val,1) || val!=0x24 || !reg(a,0x5E,0)) return false;
    const uint8_t filter[]={1,1,0,0,1,1,0xFF,2,0,0,0};
    for(unsigned i=0;i<sizeof(filter);i++) if(!reg(a,0x2B+i,filter[i])) return false;
    for(int i=0;i<12;i++) if(!reg(a,0x41+2*i,touchThreshold) ||
        !reg(a,0x42+2*i,releaseThreshold)) return false;
    // 1 ms measurement interval, 0.5 us charge time, 16 uA.
    return reg(a,0x5B,0x11) && reg(a,0x5C,0x10) && reg(a,0x5D,0x20)
        && reg(a,0x5E,0x8C) && readN(a,0x5E,&val,1) && val==0x8C;
}
bool sense(uint8_t a,uint16_t &out) {
    uint8_t b[4];
    if(!readN(a,0,b,4) || (b[1]&0x80) || b[2] || (b[3]&0x0F)) return false;
    out=b[0]|((b[1]&15)<<8);
    return true;
}
void fail(const char* msg) {
    fault=true; instrument.panic();
    AudioNoInterrupts(); strings.synth.target=0; AudioInterrupts();
    Serial.println(msg);
}
// Bench-only snapshot. The two register reads are not simultaneous.
bool snapshot(uint8_t addr,int id) {
    uint8_t samples[24],base[12];
    if(!readN(addr,4,samples,24) || !readN(addr,0x1E,base,12)) return false;
    Serial.printf("device %d  E0..11 base:filtered:delta",id);
    for(int i=0;i<12;i++) {
        int b=base[i]*4, f=samples[2*i]+256*samples[2*i+1];
        Serial.printf(" %d:%d:%d",b,f,b-f);
    }
    Serial.println();
    return true;
}
void setup() {
    for(int p:leds) { pinMode(p,OUTPUT); digitalWrite(p,HIGH); }
    Serial.begin(115200);
    strings.synth.init(AUDIO_SAMPLE_RATE_EXACT);
    AudioMemory(16);
    delay(450);
    if(!codec.enable() || !codec.volume(.46f)) { fail("codec"); return; }
    Wire1.begin(); Wire1.setClock(100000);
    single=!sendByte(mux,0);
    if(!configure(rightAddr)) { fail("deck"); return; }
    if(!single) {
        for(int i=0;i<3;i++) if(!sendByte(mux,1<<i) || !configure(leftAddr)) {
            fail("neck"); return;
        }
        if(!sendByte(mux,0)) { fail("mux"); return; }
    }
    delay(600);
    Serial.println(single ? "SOLO" : "DUO");
}
void loop() {
    static uint32_t last=0,diag=0;
    static bool monitor=false;
    for(int i=0;i<12 && usbMIDI.read();i++) {}
    int cmd=Serial.available() ? Serial.read() : -1;
    if(cmd=='r' && !fault) {
        if(!single) for(int i=0;i<3;i++)
            if(!sendByte(mux,1<<i) || !snapshot(leftAddr,i+1)) { fail("snapshot"); return; }
        if(!snapshot(rightAddr,4)) { fail("snapshot"); return; }
    }
    if(cmd=='?') {
        monitor=!monitor;
        Serial.println(fault ? "FAULT" : single ? "SOLO" : "DUO");
    }
    uint32_t now=millis();
    if(fault) { for(int p:leds) digitalWrite(p,(now/140)%2); return; }
    if(now-last<4) return;
    last=now;
    uint16_t fret[3]={},deck=0;
    if(!single) {
        for(int i=0;i<3;i++) if(!sendByte(mux,1<<i) || !sense(leftAddr,fret[i])) {
            fail("neck read"); return;
        }
    }
    if(!sense(rightAddr,deck)) { fail("deck read"); return; }
    instrument.frame(now,fret,deck,single);
    AudioNoInterrupts(); strings.synth.target=.12f*instrument.level; AudioInterrupts();
    for(int i=0;i<3;i++) digitalWrite(leds[i],i==instrument.bank && (!single || (now%1200)<950));
    digitalWrite(leds[3],instrument.state==Play || (instrument.state==Record && (now/180)%2));
    if(monitor && now-diag>=60) {
        diag=now;
        Serial.printf("%03X %03X %03X | %03X bank=%u tone=%u volume=%u loop=%u\n",
            fret[0],fret[1],fret[2],deck,instrument.bank,instrument.tone,instrument.level,instrument.state);
    }
}
