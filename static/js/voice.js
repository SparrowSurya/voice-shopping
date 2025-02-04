const startRecordingBtn = document.querySelector(".start-recording");
const stopRecordingBtn = document.querySelector(".stop-recording");
const audioVisualizer = document.querySelector(".audio-visualizer");
const messageContainer = document.getElementById("message-container");
const timeDisplay = document.getElementById("time");
const timerIcon = document.getElementById("timer-icon");

stopRecordingBtn.disabled = true;

let audioCtx;
const canvasCtx = audioVisualizer.getContext("2d");
let recordingTimer;
let recordingTime = 0;

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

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

    function showResponse(content, success) {
        if (!success) {
            showMessage(content.message, "error");
            return;
        }

        switch (content.action) {
            case "addItem": {
                let message = "Added " + content.data.length + " item";
                if (content.data.length > 1) message += "s";
                showMessage(message, "success");
                if (content.suggestions) setTimeout(showMessage("Suggestions: " + content.suggestions, "info"), 1000);
            }; break;

            case "removeItem": {
                let message = "Removed " + content.data.length + " item";
                if (content.data.length > 1) message += "s";
                showMessage(message, "success");
            }; break;

            case "searchItem": {
                let message = "Found " + content.data.length + " item";
                if (content.data.length > 1) message += "s";
                showMessage(message, "success");
            }; break;

            case "createList": {
                let message = `Created new list '${content.data.name}'`;
                showMessage(message, "success");
            }; break;

            case "deleteList": {
                let message = `Deleted shopping list '${content.data.name}'`;
                showMessage(message, "success");
            }; break;

            case "renameList": {
                let message = `Renamed shopping list to '${content.data.name}'`;
                showMessage(message, "success");
            }; break;

            default: {
                showMessage(content.message ?? "Something went wrong", "error");
            }
        }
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

    function sendVoiceCommand(text) {
        const csrfToken = document.querySelector("input[name=csrfmiddlewaretoken]").value;
        const data = JSON.stringify({"text": text});

        fetch(voiceApiEndpoint, {
            method: "POST",
            body: data,
            headers: { "X-CSRFToken": csrfToken, "Content-Type": "application/json" }
        })
        .then((response) => {
            return response.json().then((data) => {
                return { data: data, success: response.ok };
            });
        })
        .then(({ data, success}) => {
            console.log("Data:", data);
            showResponse(data, success);
        })
        .catch((error) => {
            showMessage("An unexpected error occurred.", error);
        });
    };

    let transcript = '';

    function startTimer() {
        transcript = '';
        recordingTime = 0;
        timerIcon.classList.add("text-primary");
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
        timerIcon.classList.remove("text-primary");
    }

    recognition.onstart = function() {
        startTimer();
    };

    recognition.onend = function() {
        stopTimer();

        console.log(`Recognized text: '${transcript}'`);
        if (transcript !== "") sendVoiceCommand(transcript);
    };

    recognition.onresult = function(event) {
        for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript = event.results[i][0].transcript;
        }
    };

    recognition.onerror = function(event) {
        showMessage("Error occurred in voice recognition", "error");
    };

    navigator.mediaDevices.getUserMedia({ audio: true })
        .then(function(stream) {
            visualize(stream);
        })
        .catch(function(err) {
            showMessage("Error accessing microphone: " + err, "error");
        });

    startRecordingBtn.onclick = function() {
        recognition.start();
        startRecordingBtn.disabled = true;
        stopRecordingBtn.disabled = false;
    };

    stopRecordingBtn.onclick = function() {
        recognition.stop();
        stopRecordingBtn.disabled = true;
        startRecordingBtn.disabled = false;
    };

    if (!("SpeechRecognition" in window || "webkitSpeechRecognition" in window)) {
        showMessage("Your browser does not support speech recognition!", "error");
    }

}