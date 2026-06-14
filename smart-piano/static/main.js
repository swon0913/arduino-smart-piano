const recordingBadge = document.querySelector("#recordingBadge");
const serialStatus = document.querySelector("#serialStatus");
const serialMessage = document.querySelector("#serialMessage");
const scoreStatus = document.querySelector("#scoreStatus");
const lastNote = document.querySelector("#lastNote");
const noteCount = document.querySelector("#noteCount");
const notesList = document.querySelector("#notesList");
const message = document.querySelector("#message");

const startBtn = document.querySelector("#startBtn");
const stopBtn = document.querySelector("#stopBtn");
const resetBtn = document.querySelector("#resetBtn");
const generateBtn = document.querySelector("#generateBtn");


function showMessage(text) {
  message.textContent = text;

  setTimeout(() => {
    if (message.textContent === text) {
      message.textContent = "";
    }
  }, 3000);
}


async function postJson(url) {
  const response = await fetch(url, { method: "POST" });
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.message || "요청에 실패했습니다.");
  }

  return data;
}


function updateSerialStatus(status, statusMessage) {
  serialStatus.className = "";

  if (status === "connected") {
    serialStatus.textContent = "연결됨";
    serialStatus.classList.add("good");
  } else if (status === "connecting" || status === "starting") {
    serialStatus.textContent = "연결 중";
    serialStatus.classList.add("waiting");
  } else {
    serialStatus.textContent = "연결 실패";
    serialStatus.classList.add("bad");
  }

  serialMessage.textContent = statusMessage || "-";
}


async function refreshNotes() {
  const response = await fetch("/notes");
  const data = await response.json();

  recordingBadge.textContent = data.recording ? "녹음 중" : "대기 중";
  recordingBadge.classList.toggle("recording", data.recording);

  updateSerialStatus(data.serial_status, data.serial_message);

  scoreStatus.textContent = data.score_generated ? "생성 완료" : "없음";
  scoreStatus.className = data.score_generated ? "good" : "waiting";

  lastNote.textContent = data.last_note || "-";
  noteCount.textContent = data.notes.length;

  notesList.innerHTML = "";

  if (data.notes.length === 0) {
    notesList.classList.add("empty");
    notesList.textContent = "아직 입력된 음이 없습니다.";
    return;
  }

  notesList.classList.remove("empty");

  data.notes.forEach((noteName) => {
    const chip = document.createElement("span");
    chip.className = "note-chip";
    chip.textContent = noteName;
    notesList.appendChild(chip);
  });
}


startBtn.addEventListener("click", async () => {
  try {
    const data = await postJson("/start");
    showMessage(data.message);
    refreshNotes();
  } catch (error) {
    showMessage(error.message);
  }
});


stopBtn.addEventListener("click", async () => {
  try {
    const data = await postJson("/stop");
    showMessage(data.message);
    refreshNotes();
  } catch (error) {
    showMessage(error.message);
  }
});


resetBtn.addEventListener("click", async () => {
  try {
    const data = await postJson("/reset");
    showMessage(data.message);
    refreshNotes();
  } catch (error) {
    showMessage(error.message);
  }
});


generateBtn.addEventListener("click", async () => {
  try {
    const data = await postJson("/generate");
    showMessage(data.message);
    refreshNotes();
  } catch (error) {
    showMessage(error.message);
  }
});


refreshNotes();
setInterval(refreshNotes, 500);
