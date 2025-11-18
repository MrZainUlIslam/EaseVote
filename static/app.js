// placeholder for backend URL — fill after deployment
const BASE_URL = "https://easevote.onrender.com"; // e.g. "https://easevote.onrender.com"

document.addEventListener('DOMContentLoaded', () => {
  // ----------------- Stage & Progress -----------------
  const stages = ['stage-1','stage-2','stage-3','stage-4','stage-5','stage-6']; 
  let current=0;
  const progressBar = document.getElementById('progressBar');

  function updateUI(){
    stages.forEach((id,idx)=>document.getElementById(id).classList.toggle('active', idx===current)); 
    progressBar.style.width = (current/(stages.length-1))*100 + '%'; 
    for(let i=1;i<=stages.length;i++){
      document.getElementById('dot'+i).style.background = i-1<=current? 'linear-gradient(90deg,var(--accent-1),var(--accent-2))' : 'rgba(255,255,255,0.04)'
    }
  }

  document.getElementById('btnStart').addEventListener('click',()=>{ current=1; updateUI(); });
  document.getElementById('btnAgree').addEventListener('click', ()=>{ 
    if(!document.getElementById('agreeChk').checked){ alert('Please accept the agreement to proceed'); return; }
    current=2; updateUI(); startCam('preview'); 
  });

  // ----------------- Camera -----------------
  let stream = null; 
  let currentFacing = 'environment';
  async function startCam(videoId){
    stopCam(); 
    const v = document.getElementById(videoId); 
    try{
      const constraints = { video:{ facingMode: currentFacing==='user'? 'user': 'environment', width:{ideal:1280}, height:{ideal:720} }, audio:false };
      const s = await navigator.mediaDevices.getUserMedia(constraints); 
      stream = s; v.srcObject = s; await v.play();
    }catch(e){
      console.warn('camera error',e); 
      if(videoId==='preview') document.getElementById('cnicMsg').textContent = 'Camera access needed.'; 
      if(videoId==='previewFace') document.getElementById('faceMsg').textContent = 'Camera access needed.';
    }
  }
  function stopCam(){ if(stream){ stream.getTracks().forEach(t=>t.stop()); stream=null } }
  document.getElementById('btnSwitchCam').addEventListener('click', ()=>{ currentFacing = currentFacing==='environment'? 'user': 'environment'; startCam('preview'); });

  // ----------------- CNIC Scan -----------------
  document.getElementById('btnCaptureCNIC').addEventListener('click', async ()=>{
    const video = document.getElementById('preview'); 
    const canvas = document.getElementById('tmpCanvas'); 
    canvas.width = video.videoWidth; canvas.height = video.videoHeight; 
    const ctx = canvas.getContext('2d'); ctx.drawImage(video,0,0,canvas.width,canvas.height); 
    const blob = await new Promise(r=>canvas.toBlob(r,'image/jpeg',0.9));
    const msg = document.getElementById('cnicMsg'); msg.textContent = 'Scanning...';
    // BACKEND placeholder
    setTimeout(()=>{ 
      msg.textContent=''; 
      current=3; updateUI(); 
      stopCam(); startCam('previewFace'); 
    },1000);
  });

  // ----------------- Candidate selection -----------------
  const candEls = Array.from(document.querySelectorAll('.card-cand')); 
  let selectedCandidate = null;
  candEls.forEach(el=> el.addEventListener('click', ()=>{ 
    candEls.forEach(x=>x.classList.remove('selected')); 
    el.classList.add('selected'); 
    selectedCandidate = el.dataset.val; 
    document.getElementById('candMsg').textContent=''; 
  }));
  document.getElementById('btnToPhoto').addEventListener('click', ()=>{ 
    if(!selectedCandidate){ document.getElementById('candMsg').textContent = 'Please select one candidate.'; return; } 
    current=4; updateUI(); startCam('previewFace'); 
  });

  // ----------------- Face capture -----------------
  document.getElementById('btnCaptureFace').addEventListener('click', async ()=>{
    const video = document.getElementById('previewFace'); 
    const canvas = document.getElementById('tmpCanvas'); 
    canvas.width = video.videoWidth; canvas.height = video.videoHeight; 
    const ctx = canvas.getContext('2d'); ctx.drawImage(video,0,0,canvas.width,canvas.height); 
    const blob = await new Promise(r=>canvas.toBlob(r,'image/jpeg',0.92));
    const msg = document.getElementById('faceMsg'); msg.textContent = 'Verifying face...';
    // BACKEND placeholder
    setTimeout(()=>{ msg.textContent=''; current=5; updateUI(); stopCam(); }, 1000);
  });
  document.getElementById('btnRetake').addEventListener('click', ()=>{ document.getElementById('faceMsg').textContent = ''; });
  document.getElementById('btnFinish').addEventListener('click', ()=>{ location.reload(); });

  updateUI();
});
