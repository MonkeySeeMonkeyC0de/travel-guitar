#include "engine.h"
#include "synth.h"
using namespace roam;
struct Driver {
    Synth synth;
    void on(int v,int n,int t){ synth.on(v,n,t); }
    void off(int v){ synth.off(v); }
};
Driver driver;
Engine<Driver> e(driver);
float buffer[2048];
#define EXPORT(name) extern "C" __attribute__((export_name(#name)))
EXPORT(start) void start(float rate){
    driver.synth.init(rate);
    e.armed=true;
}
EXPORT(frame) unsigned frame(unsigned t,unsigned a,unsigned b,unsigned c,unsigned deck,bool soloMode){
    uint16_t fret[]={uint16_t(a),uint16_t(b),uint16_t(c)};
    e.frame(t,fret,deck,soloMode);
    driver.synth.target=.12f*e.level;
    return e.bank | (e.tone<<4) | (e.level<<8) | (e.state<<12);
}
EXPORT(render) float* render(unsigned count){
    if(count>2048)return nullptr;
    for(unsigned i=0;i<count;i++) buffer[i]=driver.synth.sample()/32768.f;
    return buffer;
}
