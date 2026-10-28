// Optional dictation for the goal description, using the browser's Web Speech API.
// Only shown where supported. The audio goes to the browser's speech service, never to our server.
(function () {
  const box = document.querySelector("[data-voice]");
  if (!box) return;
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    document.querySelector("[data-voice-unsupported]").hidden = false;
    return;
  }
  box.hidden = false;

  const textarea = document.getElementById(box.dataset.target);
  const toggle = box.querySelector("[data-voice-toggle]");
  const status = box.querySelector("[data-voice-status]");
  const lang = box.querySelector("[data-voice-lang]");
  let recognition = null;

  toggle.addEventListener("click", function () {
    if (recognition) {
      recognition.stop();
      return;
    }
    const before = textarea.value ? textarea.value.trimEnd() + " " : "";
    recognition = new Recognition();
    recognition.lang = lang.value;
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onresult = function (event) {
      let text = "";
      for (let i = 0; i < event.results.length; i++) text += event.results[i][0].transcript;
      textarea.value = before + text;
    };
    recognition.onerror = function (event) {
      status.textContent = event.error === "not-allowed"
        ? "Microphone access was denied."
        : "Dictation stopped (" + event.error + ").";
    };
    recognition.onend = function () {
      recognition = null;
      toggle.textContent = "Start dictation";
      if (status.textContent === "Listening…") status.textContent = "";
    };

    recognition.start();
    toggle.textContent = "Stop dictation";
    status.textContent = "Listening…";
  });
})();
