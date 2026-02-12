const typeSound = document.getElementById("typeSound");
const sendSound = document.getElementById("sendSound");

document.addEventListener("keydown", () => {
  typeSound.currentTime = 0;
  typeSound.play();
});
