"""Test bench: lets a local test script talk to Home Assistant's own assistant. Only for a throwaway local copy."""
import json
from homeassistant.components import conversation
from homeassistant.components.homeassistant.exposed_entities import async_should_expose, async_expose_entity
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import Context
class V(HomeAssistantView):
    url="/api/testbench"; name="api:testbench"; requires_auth=False
    async def post(self, request):
        if request.transport.get_extra_info("peername")[0] not in ("127.0.0.1","::1","::ffff:127.0.0.1"): return self.json_message("Only this computer may use the test bench",403)
        hass=request.app["hass"]; q=await request.json(); op=q["op"]
        if op=="say":
            r=await conversation.async_converse(hass,q["text"],q.get("cid"),Context(),"en",agent_id=q.get("agent")); d=r.as_dict()
            return self.json({"reply":d["response"]["speech"].get("plain",{}).get("speech"),"type":d["response"]["response_type"],"cid":d["conversation_id"],"continue":d.get("continue_conversation")})
        if op=="state": s=hass.states.get(q["id"]); return self.json({"state":s and s.state,"name":s and s.name,"attrs":{k:str(v) for k,v in (s.attributes if s else {}).items()}})
        if op=="exposed": return self.json({s.entity_id:{"name":s.name,"exposed":async_should_expose(hass,"conversation",s.entity_id),"class":s.attributes.get("device_class")} for s in hass.states.async_all()})
        if op=="expose": async_expose_entity(hass,"conversation",q["id"],q["on"]); return self.json({})
        if op=="activity":
            from datetime import timedelta
            from homeassistant.components.logbook.processor import EventProcessor
            from homeassistant.components.logbook.helpers import async_determine_event_types
            from homeassistant.util import dt as dt_util
            p=EventProcessor(hass,async_determine_event_types(hass,q["ids"],None),q["ids"],None,None,False,True); n=dt_util.utcnow()
            r=await hass.async_add_executor_job(p.get_events,n-timedelta(hours=1),n); return self.json(json.loads(json.dumps(r,default=str)))
        if op=="states": return self.json({x.entity_id:x.state for x in hass.states.async_all(q["domains"])})
        if op=="restore":   # switch simple things back to how they started
            for i,v in q["states"].items():
                d=i.split(".")[0]; x=hass.states.get(i)
                if x and x.state!=v and d in("light","switch","fan","media_player","humidifier") and v in("on","off"): await hass.services.async_call(d,"turn_"+v,{"entity_id":i},blocking=True)
                if x and x.state!=v and d=="cover" and v in("open","closed"): await hass.services.async_call(d,"open_cover" if v=="open" else "close_cover",{"entity_id":i},blocking=True)
                if x and x.state!=v and d=="climate": await hass.services.async_call(d,"set_hvac_mode",{"entity_id":i,"hvac_mode":v},blocking=True)
            return self.json({})
        if op=="rename":
            from homeassistant.helpers import device_registry as dr, entity_registry as er
            dr.async_get(hass).async_update_device(er.async_get(hass).async_get(q["id"]).device_id,name_by_user=q["name"]); return self.json({})
        if op=="screen_session":   # a local test person, so that the real interface can be photographed
            from datetime import timedelta
            us=[u for u in await hass.auth.async_get_users() if u.name=="Test person"]; u=us[0] if us else await hass.auth.async_create_user("Test person",group_ids=["system-admin"])
            r=await hass.auth.async_create_refresh_token(u,client_id="http://127.0.0.1:8199/",access_token_expiration=timedelta(hours=2)); return self.json({"access_token":hass.auth.async_create_access_token(r),"refresh_token":r.token})
        if op=="call": await hass.services.async_call(q["domain"],q["service"],q["data"],blocking=True); return self.json({})
        if op=="flow":
            r=await hass.config_entries.flow.async_init(q["domain"],context={"source":"user"})
            for step in q["steps"]: r=await hass.config_entries.flow.async_configure(r["flow_id"],step)
            e=r.get("result"); return self.json({"type":str(r["type"]),"errors":r.get("errors"),"step":r.get("step_id"),"entry":getattr(e,"entry_id",None),"subs":[dict(s.data)|{"_t":s.title} for s in e.subentries.values()] if e else None})
        if op=="sub":
            r=await hass.config_entries.subentries.async_init((q["entry"],"conversation"),context={"source":"user"}); sch=r.get("data_schema"); d=[(str(k),str(getattr(k,"description",None)), (k.default() if callable(getattr(k,"default",None)) else None).__str__()) for k in sch.schema] if sch else None
            if q.get("data") is not None: r=await hass.config_entries.subentries.async_configure(r["flow_id"],q["data"])
            return self.json({"type":str(r["type"]),"errors":r.get("errors"),"schema":d})
async def async_setup(hass,config): hass.http.register_view(V()); return True
