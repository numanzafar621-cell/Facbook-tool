from flask import Flask, render_template_string, request, jsonify
import yt_dlp

app = Flask(__name__)

HTML_UI = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Downloader</title>

<style>
*{
box-sizing:border-box;
margin:0;
padding:0;
font-family:Arial;
}

/* MAIN WRAPPER */
.wrapper{
width:100%;
display:flex;
justify-content:center;
align-items:center;
}

/* BOX */
.box{
width:100%;
max-width:260px;
text-align:center;
}

/* TITLE */
.title{
color:#8000ff;
font-size:15px;
font-weight:bold;
margin-bottom:6px;
}

/* INPUT */
input{
width:100%;
padding:8px;
border:1px solid #ccc;
border-radius:6px;
margin-bottom:6px;
font-size:13px;
text-align:center;
}

/* DOWNLOAD BUTTON */
button{
width:100%;
padding:8px;
border:none;
border-radius:6px;
background:#8000ff;
color:#fff;
font-size:13px;
font-weight:bold;
cursor:pointer;
margin-bottom:5px;
}

button:hover{
background:#5e00cc;
}

/* RESULT */
.result{
margin-top:5px;
}

/* QUALITY BUTTON */
.qbtn{
display:inline-block;
padding:4px 8px;
margin:2px;
font-size:11px;
background:#8000ff;
color:#fff;
border-radius:10px;
cursor:pointer;
}

.qbtn:hover{
background:#5e00cc;
}

/* MOBILE */
@media(max-width:480px){
.box{
max-width:100%;
}
}
</style>
</head>

<body>

<div class="wrapper">
  <div class="box">

    <div class="title">Enter Facebook Video URL</div>

    <input type="text" id="url" placeholder="Paste link here">

    <button onclick="getVideo()">Download</button>

    <div id="result" class="result"></div>

  </div>
</div>

<script>
async function getVideo(){
let url = document.getElementById("url").value.trim();
let result = document.getElementById("result");

if(!url){
alert("Paste link first");
return;
}

result.innerHTML = "Loading...";

try{
let res = await fetch("/analyze",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({url:url})
});

let data = await res.json();

if(data.success){
let html = "";
data.links.forEach(v=>{
html += `<span class="qbtn" onclick="downloadVideo('${v.url}')">${v.quality}</span>`;
});
result.innerHTML = html;
}else{
result.innerHTML = "Not found";
}

}catch(e){
result.innerHTML = "Error";
}
}

function downloadVideo(link){
window.location.href = link;
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_UI)

@app.route("/analyze", methods=["POST"])
def analyze():
    url = request.json.get("url")

    try:
        ydl_opts = {'quiet': True, 'format': 'best'}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = info.get("formats", [])
            links = []

            for f in formats:
                if f.get("vcodec") != "none":
                    h = f.get("height", 0)

                    if h >= 2160:
                        q = "4K"
                    elif h >= 1080:
                        q = "1080p"
                    elif h >= 720:
                        q = "HD"
                    else:
                        q = "SD"

                    if not any(x["quality"] == q for x in links):
                        links.append({"quality": q, "url": f["url"]})

            return jsonify({"success": True, "links": links})

    except:
        return jsonify({"success": False})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)