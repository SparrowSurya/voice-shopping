const startRecordingBtn = document.querySelector(".start-recording");
const stopRecordingBtn = document.querySelector(".stop-recording");
const audioVisualizer = document.querySelector(".audio-visualizer");
const messageContainer = document.getElementById("message-container");
const timeDisplay = document.getElementById("time");

stopRecordingBtn.disabled = true;

let audioCtx;
const canvasCtx = audioVisualizer.getContext("2d");
let recordingTimer;
let recordingTime = 0;

function showMessage(message, type = "success") {
    const alertClasses = {
        success: "alert-success",
        error: "alert-danger",
        info: "alert-primary"
    };

    const alertClass = alertClasses[type] || "alert-info";

    const alert = document.createElement("div");
    alert.className = `alert ${alertClass} shadow-sm`;
    alert.textContent = message;

    messageContainer.appendChild(alert);

    setTimeout(() => {
        alert.remove();
    }, 4000);
}

function visualize(stream) {
    if (!audioCtx) {
        audioCtx = new AudioContext();
    }

    const source = audioCtx.createMediaStreamSource(stream);
    const bufferLength = 2048;
    const analyser = audioCtx.createAnalyser();
    analyser.fftSize = bufferLength;
    const dataArray = new Uint8Array(bufferLength);

    source.connect(analyser);

    draw();

    function draw() {
        const WIDTH = audioVisualizer.width;
        const HEIGHT = audioVisualizer.height;

        requestAnimationFrame(draw);

        analyser.getByteTimeDomainData(dataArray);

        canvasCtx.fillStyle = "#1c1e21";
        canvasCtx.fillRect(0, 0, WIDTH, HEIGHT);

        canvasCtx.lineWidth = 2;
        canvasCtx.strokeStyle = "#0d6efd";

        canvasCtx.beginPath();

        let sliceWidth = (WIDTH * 1.0) / bufferLength;
        let x = 0;

        for (let i = 0; i < bufferLength; i++) {
            let v = dataArray[i] / 128.0;
            let y = (v * HEIGHT) / 2;

            if (i === 0) {
                canvasCtx.moveTo(x, y);
            } else {
                canvasCtx.lineTo(x, y);
            }

            x += sliceWidth;
        }

        canvasCtx.lineTo(audioVisualizer.width, audioVisualizer.height / 2);
        canvasCtx.stroke();
    }
}

function sendVoiceCommand(audioBlob) {
    let formData = new FormData();
    formData.append("audio", audioBlob, "audio.webm");

    fetch(voiceApiEndpoint, { method: "POST", body: formData })
        .then((response) => response.json())
        .then((data) => {
            console.log("Data:", data);
        })
        .catch((error) => {
            console.error("Error:", error);
        });
}

function startTimer() {
    recordingTime = 0;
    timeDisplay.textContent = "00:00";

    recordingTimer = setInterval(() => {
        recordingTime++;
        const minutes = String(Math.floor(recordingTime / 60)).padStart(2, "0");
        const seconds = String(recordingTime % 60).padStart(2, "0");
        timeDisplay.textContent = `${minutes}:${seconds}`;
    }, 1000);
}

function stopTimer() {
    clearInterval(recordingTimer);
    timeDisplay.textContent = "00:00";
}

if (navigator.mediaDevices.getUserMedia) {
    const constraints = { audio: true };
    let chunks = [];

    let onSuccess = function (stream) {
        const mediaRecorder = new MediaRecorder(stream);

        visualize(stream);

        startRecordingBtn.onclick = function () {
            mediaRecorder.start();
            stopRecordingBtn.disabled = false;
            startRecordingBtn.disabled = true;

            startTimer();
        };

        stopRecordingBtn.onclick = function () {
            mediaRecorder.stop();
            stopRecordingBtn.disabled = true;
            startRecordingBtn.disabled = false;

            stopTimer();
        };

        mediaRecorder.onstop = function (e) {
            const blob = new Blob(chunks, { type: mediaRecorder.mimeType });
            chunks = [];
            sendVoiceCommand(blob);
        };

        mediaRecorder.ondataavailable = function (e) {
            chunks.push(e.data);
        };
    };

    let onError = function (err) {
        showMessage("Error accessing microphone: " + err, "error");
        console.log("The following error occurred: " + err);
    };

    navigator.mediaDevices.getUserMedia(constraints).then(onSuccess, onError);
} else {
    showMessage("Your browser does not support audio recording!", "error");
}
