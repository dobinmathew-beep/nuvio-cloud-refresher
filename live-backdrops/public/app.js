(function(){
const langs=["hindi","tamil","malayalam","telugu"];
const kinds=["movies","series","combined"];
const styles=["wall","cascade","spotlight","filmstrip","gallery"];
const names=["Poster Wall","Diagonal Cascade","Spotlight","Filmstrip","Floating Gallery"];
let lang="hindi",kind="movies";
const $=id=>document.getElementById(id);
function updateLinks(){
  const path="/backdrops/"+lang+"/"+kind+"/";
  document.querySelectorAll(".tile").forEach((tile,i)=>{
    const style=styles[i],img=tile.querySelector("img"),a=tile.querySelector("a");
    img.src=path+style+".jpg";a.href=img.src;
  });
  $("feature-image").src=path+"spotlight.jpg";
  $("endpoint").textContent=path+"spotlight.jpg";
  $("status-endpoint").textContent="/status/"+lang+"/"+kind+"/spotlight.json";
}
async function updateStatus(){
  $("feature-title").textContent="Loading the latest title…";
  $("feature-status").textContent="Checking catalogue…";
  updateLinks();
  try{
    const r=await fetch("/status/"+lang+"/"+kind+"/spotlight.json",{cache:"no-store"});
    if(!r.ok)throw new Error("HTTP "+r.status);
    const data=await r.json();
    const centre=data.centerMovie;
    $("feature-title").textContent=centre?centre.name:(data.movies[0]&&data.movies[0].name)||"Latest catalogue titles";
    $("feature-detail").textContent=data.movies.length+" catalogue titles · "+data.language+" · "+data.kind;
    $("feature-status").textContent="✓ "+data.state+" · checked "+data.day+" (Oman)";
  }catch(e){
    $("feature-title").textContent="Backdrop preview unavailable";
    $("feature-detail").textContent="The catalogue or image source could not be reached. The original site has not been changed.";
    $("feature-status").textContent="Preview error: "+e.message;
  }
}
document.querySelectorAll("[data-lang]").forEach(b=>b.addEventListener("click",()=>{
  lang=b.dataset.lang;document.querySelectorAll("[data-lang]").forEach(x=>x.classList.toggle("active",x===b));updateStatus();
}));
document.querySelectorAll("[data-kind]").forEach(b=>b.addEventListener("click",()=>{
  kind=b.dataset.kind;document.querySelectorAll("[data-kind]").forEach(x=>x.classList.toggle("active",x===b));updateStatus();
}));
updateStatus();
})();