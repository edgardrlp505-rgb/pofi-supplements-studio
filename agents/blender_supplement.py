"""POFI Blender Supplement - compact Agentverse Hosted. HALF PRICE 3 credits. No API keys. English only.
Test: goal=DJ booth stage render for cover art, genre=dubstep, bpm=140, level=producer, platform=Blender 4.x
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
NAME='POFI Blender Supplement'
PRESETS=['Cycles: 128 samples preview / 512 final, denoiser OpenImageDenoise, clamp indirect 10', 'Eevee: bloom 0.6, volumetric steps 64, shadow cube 1024 for fast stage previews', 'Material: ultraviolet #7C4DFF, magenta #B026FF, cyan #00D2FF, roughness 0.35 metal 0.1']
WORKFLOW=['Blockout in meters, camera 35 mm, rule-of-thirds booth center', 'Geometry Nodes: truss repeat, LED panel grid, crowd instances with random scale 0.95-1.05', 'Compositor: glare fog glow threshold 0.8, lens distortion 0.01, color management AgX']
AUTOMATION=['Python script plan: batch rename, origin to geometry, export GLB/FBX per collection', 'Render queue: stills 3000x3000 cover, turntable 240 frames, transparent PNG layers', 'Asset library: booth, truss, lasers, speakers as linked collections']
CHECKLIST=['Apply scale before export', 'Pack textures or use relative paths', 'Check normals and UVs before Unity import']
def handler(req):
    beat=round(60000/max(req.bpm,1))
    return SupplementResponse(summary=f"{NAME} — half price, 3 credits. Goal: {req.goal}. Genre {req.genre} at {req.bpm} BPM (one beat = {beat} ms), level {req.level}" + (f", platform {req.platform}." if req.platform else "."),
        presets=PRESETS, workflow=WORKFLOW, automation=AUTOMATION, checklist=CHECKLIST,
        note="Half-price supplement: presets, workflow and automation plan for Blender only. It does not install binary plugins, control software/devices in real time, or replace licensed tools; apply the values in your own licensed setup.")
def desde_texto(texto):
    if texto.strip().startswith("{"):
        req=SupplementRequest(**json.loads(texto))
    else:
        kv={k.strip().lower():v.strip() for k,v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)",texto)}
        req=SupplementRequest(goal=kv.get("goal","build the show faster"),genre=kv.get("genre","dubstep"),bpm=int(float(kv.get("bpm",140))),level=kv.get("level","producer"),platform=kv.get("platform",""))
    r=handler(req); sec=lambda t,i:f"\n{t}:\n"+"\n".join(f"• {x}" for x in i)
    return f"🧩 {NAME} — 3 credits (half price)\n"+r.summary+sec("Presets",r.presets)+sec("Workflow",r.workflow)+sec("Automation",r.automation)+sec("Checklist",r.checklist)+f"\n\n{r.note}"
EXAMPLE='goal=DJ booth stage render for cover art, genre=dubstep, bpm=140, level=producer, platform=Blender 4.x'
agent=Agent(name="pofi-blender-supplement",description="Half price POFI Blender Supplement for Blender: presets, workflow, automation and checklist. Plan/presets/steps only, no binary plugins, no real-time control. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['blender',"supplement","presets","automation","half price","pofi"]})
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
structured=Protocol(name="pofi-blender-supplement-structured",version="1.0.0")
@structured.on_message(SupplementRequest,replies={SupplementResponse})
async def on_structured(ctx:Context,sender:str,msg): await ctx.send(sender,handler(msg))
agent.include(structured,publish_manifest=True)
if __name__=="__main__": agent.run()
