#pragma once
#include <math.h>
#include <stdint.h>
namespace roam {
// Six harmonic modes per pluck. Tables are initialized before the audio ISR runs.
struct Synth {
    struct Voice {
        uint32_t phase=0,delta=0;
        float gain[6]={}, decay[6]={}, attack=0, tail=0, last=0;
        bool live=false;
    } v[12];
    float sine[1024], smooth=0, target=.24f;
    uint32_t step[128];
    void init(float rate) {
        for(int i=0;i<1024;i++) sine[i]=sinf(6.28318530718f*i/1024);
        for(int i=0;i<128;i++) step[i]=uint32_t(4294967296.0*440.0*pow(2.0,(i-69)/12.0)/rate+.5);
    }
    void off(int i) {
        auto &a=v[i]; a.live=false; a.tail=a.last;
    }
    void on(int i,int note,int tone) {
        static constexpr float weights[3][6]={
            {.53f,.22f,.10f,.07f,.05f,.03f},
            {.35f,.04f,.31f,.03f,.24f,.03f},
            {.77f,.18f,.04f,.01f,0,0}};
        static constexpr float damping[3]={.000034f,.000020f,.000092f};
        auto &a=v[i]; a.tail=a.last; a.phase=0; a.delta=step[note]; a.attack=0;
        for(int j=0;j<6;j++) {
            a.gain[j]=weights[tone][j]; a.decay[j]=1.f-damping[tone]*(1+j*.9f);
        }
        a.live=true;
    }
    int16_t sample() {
        float sum=0;
        for(auto &a:v) {
            float x=0;
            if(a.live) {
                a.phase+=a.delta;
                for(unsigned j=0;j<6;j++) {
                    x+=sine[(a.phase*(j+1))>>22]*a.gain[j];
                    a.gain[j]*=a.decay[j];
                }
                a.attack+=.035f*(1-a.attack); x*=a.attack;
            }
            a.tail*=.965f;
            if(fabsf(a.tail)<.000001f) a.tail=0;
            a.last=x+a.tail; sum+=a.last;
        }
        smooth+=.003f*(target-smooth);
        float y=sum*.19f;
        return int16_t(31000.f*smooth*y/(1.f+fabsf(y)));
    }
};
}
