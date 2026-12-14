#pragma once
#include <stdint.h>
#include <math.h>

// E2 A2 D3 G3 B3 E4 from the player's near edge to the far edge.
namespace roam {
constexpr uint8_t tuning[6]={40,45,50,55,59,64};
constexpr uint8_t solo[3][6]={{0,2,2,0,0,0},{255,3,2,0,1,0},{3,2,0,0,0,3}};
constexpr unsigned maxEvents=192;
constexpr uint32_t maxTime=12000, minTime=300, ttl=4000;
enum State {Idle,Record,Play};
struct Event { uint16_t time; uint8_t s,note,tone; };

inline uint8_t pitch(const uint16_t* frets,unsigned s,unsigned bank,bool single) {
    unsigned fret=0;
    if(single) {
        fret=solo[bank][s];
        if(fret==255) return 0;
    } else {
        for(unsigned col=0;col<6;col++)
            if(frets[col/2] & (1u<<(11-2*s-col%2))) fret=col+1+bank*5;
    }
    return tuning[s]+fret;
}

// IO supplies on(voice,note,tone) and off(voice). One voice per string per layer.
template<class IO> struct Engine {
    IO &io;
    constexpr explicit Engine(IO &out):io(out){}
    State state=Idle;
    uint8_t bank=0,tone=0,level=2;
    uint16_t prev=0;
    bool armed=false;
    uint32_t start=0,length=0,triggered[12]={};
    unsigned used=0,next=0;
    uint8_t active[12]={};
    Event tape[maxEvents]={};
    void stop(unsigned v) {
        if(active[v]) io.off(v);
        active[v]=0;
    }
    void strike(unsigned v,uint8_t note,uint8_t sound,uint32_t now) {
        stop(v);
        if(!note) return;
        active[v]=note;
        triggered[v]=now;
        io.on(v,note,sound);
    }
    void clear() {
        for(unsigned v=6;v<12;v++) stop(v);
        state=Idle; used=next=length=0;
    }
    void panic() {
        for(unsigned v=0;v<6;v++) stop(v);
        clear(); armed=false;
    }
    void finish(uint32_t now) {
        if(!used || now-start<minTime) { clear(); return; }
        length=now-start;
        if(length>maxTime) length=maxTime;
        if(tape[used-1].time>=length) length=tape[used-1].time+1;
        start=now; next=0; state=Play;
    }
    void tick(uint32_t now) {
        for(unsigned v=0;v<12;v++) if(active[v] && now-triggered[v]>=ttl) stop(v);
        if(state==Record && now-start>=maxTime) finish(now);
        if(state!=Play) return;
        if(now-start>=length) {
            start+=((now-start)/length)*length; next=0;
        }
        while(next<used && tape[next].time<=now-start) {
            const Event &e=tape[next++];
            strike(6+e.s,e.note,e.tone,now);
        }
    }
    void frame(uint32_t now,const uint16_t* frets,uint16_t deck,bool single) {
        // Even electrodes from top are controls (10,8,6,4,2,0).
        uint16_t rise=deck & ~prev;
        prev=deck;
        if(!armed) { armed=(deck==0); return; }
        if(deck & (1u<<4)) { panic(); return; }
        if(rise & (1u<<10)) bank=(bank+1)%3;
        if(rise & (1u<<8)) tone=(tone+1)%3;
        if(rise & (1u<<2)) { if(level) level--; }
        else if((rise & 1u) && level<6) level++;
        if(rise & (1u<<6)) {
            if(state==Idle) { state=Record; start=now; used=0; }
            else if(state==Record) finish(now);
            else clear();
        }
        tick(now);
        for(unsigned s=0;s<6;s++) if(rise & (1u<<(11-2*s))) {
            uint8_t n=pitch(frets,s,bank,single);
            strike(s,n,tone,now);
            if(state==Record && used<maxEvents) {
                tape[used++]={uint16_t(now-start),uint8_t(s),n,tone};
                if(used==maxEvents) finish(now);
            }
        }
    }
};
}
