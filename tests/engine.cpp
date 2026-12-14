#include "engine.h"
#include "synth.h"
#include <cassert>
#include <cstdio>
#include <cmath>
using namespace roam;
struct Sink {
    int n[12]={},count=0;
    void on(unsigned v,int m,int t) { assert(v<12 && !n[v] && m>=40 && m<=80 && t<3); n[v]=m; ++count; }
    void off(unsigned v) {assert(n[v]); n[v]=0;}
};
int main(){
    uint16_t f[3]={};
    Sink sink;
    Engine<Sink> e(sink);
    for(int s=0;s<6;s++) for(int bank=0;bank<3;bank++) {
        assert(pitch(f,s,bank,false)==tuning[s]);
        for(int c=0;c<6;c++){
            f[c/2]=1u<<(11-2*s-c%2);
            assert(pitch(f,s,bank,false)==tuning[s]+c+1+bank*5);
            for(int i=0;i<6;i++) if(i!=s) assert(pitch(f,i,bank,false)==tuning[i]);
            f[c/2]=0;
        }
    }
    assert(!pitch(f,0,1,true));
    f[2]=1024;f[0]=2048;
    assert(pitch(f,0,0,false)==46);
    const uint32_t t=0xffffff00;
    auto frame=[&](unsigned dt,unsigned mask){ e.frame(t+dt,f,mask,false); };
    frame(0,0xaaa);assert(!sink.count);
    frame(1,0);frame(2,64);frame(4,0);frame(10,0xaaa);frame(14,0xaaa);
    assert(e.used==6 && sink.count==6 && sink.n[0]==46);
    frame(20,0);frame(502,64);assert(e.length==500 && e.state==Play);
    frame(510,0);assert(sink.n[6]==46 && sink.count==12);
    frame(1010,0);assert(sink.count==18);
    frame(1100,64);assert(e.state==Idle && !sink.n[6]);
    frame(1110,16);for(int x:sink.n) assert(!x);
    frame(1200,0);frame(1205,1024|256);assert(e.bank==1 && e.tone==1);
    frame(1210,0);frame(1215,2);assert(sink.n[5]==64);
    frame(5215,0);assert(!sink.n[5]);
    for(unsigned i=0;i<15;i++) {frame(5300+i*10,1);frame(5305+i*10,0);}
    assert(e.level==6);
    for(unsigned i=0;i<15;i++) {frame(5500+i*10,4);frame(5505+i*10,0);}
    assert(e.level==0);
    frame(5700,64);frame(5705,0);frame(5720,2);frame(17700,0);
    assert(e.state==Play && e.length==12000);
    e.panic();frame(18000,0);frame(18005,64);frame(18006,0);
    for(unsigned i=0;i<32;i++){frame(18100+i*20,0xaaa);frame(18110+i*20,0);}
    assert(e.used==maxEvents && e.state==Play && e.length>e.tape[191].time);
    Synth a; a.init(44100);
    for(int m=40;m<=80;m++){
        double hz=a.step[m]*44100./4294967296.;
        assert(std::abs(hz-440*pow(2.,(m-69)/12.))<.001);
    }
    for(int i=0;i<12;i++) a.on(i,40+i,i%3);
    int peak=0;
    for(int i=0;i<44100;i++){
        int z=std::abs(int(a.sample())); if(z>peak)peak=z;
    }
    assert(peak>500 && peak<31000);
    for(int i=0;i<12;i++)a.off(i);
    for(int i=0;i<500;i++)a.sample();
    assert(a.sample()==0);
    puts("PASS fret map, solo, rollover, loop limits, kill, levels, six plus six voices and tuning");
}
