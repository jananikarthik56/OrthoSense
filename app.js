let screeningId=null;

const pages=["dashboard","screening","movement","results"];
function show(id){
  pages.forEach(p=>document.getElementById(p).classList.toggle("active",p===id));
  document.querySelectorAll(".nav").forEach(n=>n.classList.toggle("active",n.dataset.page===id));
  const titles={dashboard:["Good morning","Welcome to your screening workspace."],screening:["New screening","Capture patient and symptom information."],movement:["Movement assessment","Record real movement data from the OrthoSense sensor."],results:["Screening results","AI-assisted screening support."]};
  document.getElementById("pageTitle").textContent=titles[id][0];
  document.getElementById("pageSub").textContent=titles[id][1];
  if(id==="movement") loadPorts();
}
document.querySelectorAll(".nav").forEach(n=>n.onclick=()=>show(n.dataset.page));

document.getElementById("patientForm").onsubmit=async e=>{
 e.preventDefault();
 const payload={patient_code:patient_code.value,name:name.value,age:age.value,sex:sex.value,location:location.value,contact:contact.value};
 const r=await fetch("/api/start-screening",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
 const d=await r.json(); if(!r.ok)return alert(d.error);
 screeningId=d.screening_id;
 document.getElementById("patientForm").classList.add("hidden");
 document.getElementById("qForm").classList.remove("hidden");
 document.getElementById("stepNo").textContent="2";
};

document.getElementById("qForm").onsubmit=async e=>{
 e.preventDefault();
 const d={screening_id:screeningId,pain:pain.value,pain_severity:pain_severity.value,walking:walking.value,stairs:stairs.value,stiffness:stiffness.value,inactivity_stiffness:inactivity_stiffness.value,standing:standing.value,mobility:mobility.value,injury:injury.value,surgery:surgery.value,duration:duration.value,notes:notes.value};
 const r=await fetch("/api/questionnaire",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(d)});
 if(!r.ok)return alert("Could not save questionnaire.");
 document.getElementById("qForm").classList.add("hidden");
 document.getElementById("review").classList.remove("hidden");
 document.getElementById("stepNo").textContent="3";
};

async function loadPorts(){
 const r=await fetch("/api/ports"); const d=await r.json();
 port.innerHTML=d.length?d.map(x=>`<option value="${x.device}">${x.device} — ${x.description}</option>`).join(""):`<option>No Arduino ports found</option>`;
}
async function connectSensor(){
 if(!screeningId){alert("Start a screening first.");return}
 const s=await fetch("/api/movement/start",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({screening_id:screeningId})});
 const sd=await s.json();
 const r=await fetch("/api/movement/connect",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({port:port.value,session_id:sd.session_id})});
 const d=await r.json(); if(!r.ok)return alert(d.error);
 sensorMsg.textContent="Waiting for Arduino sensor data…";
 poll();
}
function poll(){
 fetch("/api/sensor").then(r=>r.json()).then(d=>{
   if(d.last&&!d.last.error){
     ["ax","ay","az","gx","gy","gz"].forEach(k=>document.getElementById(k).textContent=Number(d.last[k]).toFixed(3));
     deviceBadge.className="badge on"; deviceBadge.textContent="● Connected";
     sensorMsg.textContent="Receiving live MPU6050 readings.";
   }
   if(d.running||d.connected)setTimeout(poll,300);
 });
}
async function stopMovement(){await fetch("/api/movement/stop",{method:"POST"});sensorMsg.textContent="Movement session stopped."}
async function analyze(){
 if(!screeningId){alert("Start a screening first.");return}
 const r=await fetch("/api/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({screening_id:screeningId})});
 const d=await r.json(); if(!r.ok)return alert(d.error);
 resultLevel.textContent=d.level; resultText.textContent=d.summary; show("results");
}
loadPorts();
