/* Preview only: no backend, so a sample first reply stands in for the chat (heymoon-landing, hero/SampleReply.tsx). */
document.addEventListener("hm:chat-start",function(e){e.preventDefault();
 var f=e.target,d=e.detail,c=JSON.parse(f.dataset.copy).sample,cr=d.kind==="handle"||d.kind==="creator",old=f.querySelector(".cb-sample"),n=f.querySelector("template").content.firstElementChild.cloneNode(true);
 n.querySelector("[data-a]").textContent=cr?"MoonSearch AI":"MoonShot AI";n.querySelector("[data-w]").textContent=cr?c.creator:c.brand;
 n.querySelector("[data-q]").textContent=d.raw.trim();
 n.querySelector("[data-r]").textContent=(d.kind==="store"?c.store:d.kind==="handle"?c.handle:d.kind==="creator"?c.creatorReply:c.words).replace("{{v}}",d.value);
 if(old)old.remove();f.appendChild(n);n.scrollIntoView({block:"nearest",behavior:"smooth"})});
