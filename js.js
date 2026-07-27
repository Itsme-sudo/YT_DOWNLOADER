function download(){

fetch("/download",{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
url:document.getElementById("url").value,
audio:document.getElementById("audio").checked
})
});

}

setInterval(()=>{

fetch("/progress")
.then(r=>r.json())
.then(data=>{

document.getElementById("status").innerHTML=data.status;

document.getElementById("progress").style.width=data.percent+"%";

});

},500);
