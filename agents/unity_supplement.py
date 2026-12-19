"""POFI Unity Supplement - compact Agentverse Hosted. HALF PRICE 3 credits. No API keys. English only.
Test: goal=virtual rave club with lasers synced to BPM, genre=dubstep, bpm=140, level=producer, platform=PC and Meta Quest
By Cyclone / DJ LOPZY. Presets/steps only, no binary plugins, no real-time control."""
import json,re
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec
class SupplementRequest(Model):
    goal: str = Field(default="build the show faster")
    genre: str = Field(default="dubstep")
    bpm: int = Field(default=140, ge=60, le=220)
    level: str = Field(default="producer")
    platform: str = Field(default="")
class SupplementResponse(Model):
    summary: str
    presets: list[str]
    workflow: list[str]
    automation: list[str]
    checklist: list[str]
    note: str
NAME='POFI Unity Supplement'
PRESETS=['BpmClock: beat = 60/BPM, pulse scale 1.0->1.08 on kick, laser hue rotate 0.02/beat', 'CrowdAgent: 300 instanced avatars, bounce amplitude by energy 0-1, LOD at 15 m', 'URP preset: bloom threshold 0.9 intensity 0.6, fog density 0.015, MSAA 4x PC / 2x Quest']
WORKFLOW=['Scene: Booth / Crowd / Lasers / LEDWall prefabs, one directional + baked emissive', 'Timeline: intro 8 bars, build 16, drop markers every 4 bars synced to audio clock', 'Input: keyboard 1-8 scenes, MIDI CC1 energy, OSC /pofi/energy from show control']
AUTOMATION=['AudioSource.time drives beat phase; never use frame count for sync', 'Addressables for skins/venues; quality tiers auto by FPS <45', 'Build: IL2CPP, ASTC textures Quest, target 72 fps, profiler markers on']
CHECKLIST=['Test on target device, not only editor', 'No strobe above 3 flashes/sec without warning', 'Backup project + version control before package imports']
def handler(req):
    beat=round(60000/max(req.bpm,1))
    return SupplementResponse(summary=f"{NAME} — half price, 3 credits. Goal: {req.goal}. Genre {req.genre} at {req.bpm} BPM (one beat = {beat} ms), level {req.level}" + (f", platform {req.platform}." if req.platform else "."),
        presets=PRESETS, workflow=WORKFLOW, automation=AUTOMATION, checklist=CHECKLIST,
        note="Half-price supplement: presets, workflow and automation plan for Unity only. It does not install binary plugins, control software/devices in real time, or replace licensed tools; apply the values in your own licensed setup.")
def desde_texto(texto):
    if texto.strip().startswith("{"):
        req=SupplementRequest(**json.loads(texto))
    else:
        kv={k.strip().lower():v.strip() for k,v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)",texto)}
        req=SupplementRequest(goal=kv.get("goal","build the show faster"),genre=kv.get("genre","dubstep"),bpm=int(float(kv.get("bpm",140))),level=kv.get("level","producer"),platform=kv.get("platform",""))
    r=handler(req); sec=lambda t,i:f"\n{t}:\n"+"\n".join(f"• {x}" for x in i)
    return f"🧩 {NAME} — 3 credits (half price)\n"+r.summary+sec("Presets",r.presets)+sec("Workflow",r.workflow)+sec("Automation",r.automation)+sec("Checklist",r.checklist)+f"\n\n{r.note}"
EXAMPLE='goal=virtual rave club with lasers synced to BPM, genre=dubstep, bpm=140, level=producer, platform=PC and Meta Quest'
agent=Agent(name="pofi-unity-supplement",description="Half price POFI Unity Supplement for Unity: presets, workflow, automation and checklist. Plan/presets/steps only, no binary plugins, no real-time control. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['unity',"supplement","presets","automation","half price","pofi"]})
chat=Protocol(spec=chat_protocol_spec)
@chat.on_message(ChatMessage)
async def on_chat(ctx:Context,sender:str,msg:ChatMessage):
    await ctx.send(sender,ChatAcknowledgement(timestamp=datetime.now(timezone.utc),acknowledged_msg_id=msg.msg_id))
    try: respuesta=desde_texto(msg.text() or "")
    except Exception as e: respuesta=f"I could not process that ({e}). Try: {EXAMPLE}"
    await ctx.send(sender,ChatMessage(timestamp=datetime.now(timezone.utc),msg_id=uuid4(),content=[TextContent(type="text",text=respuesta)]))
@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx:Context,sender:str,msg:ChatAcknowledgement): pass
agent.include(chat,publish_manifest=True)
structured=Protocol(name="pofi-unity-supplement-structured",version="1.0.0")
@structured.on_message(SupplementRequest,replies={SupplementResponse})
async def on_structured(ctx:Context,sender:str,msg): await ctx.send(sender,handler(msg))
agent.include(structured,publish_manifest=True)
if __name__=="__main__": agent.run()
