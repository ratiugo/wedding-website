// The gallery's full-screen view: tap a photo to open it, then the arrows, arrow keys
// or a swipe to move through them. Escape, the X or a tap outside the photo closes it.
// Without JavaScript each photo is still a plain link to its large copy.

const links = [...document.querySelectorAll("#gallery a")];
const lightbox = document.getElementById("lightbox");
const image = lightbox.querySelector("img");
let current = 0;

function show(index) {
  current = (index + links.length) % links.length;
  image.src = links[current].href;
  image.alt = links[current].querySelector("img").alt;
}

links.forEach((link, index) => {
  link.addEventListener("click", (event) => {
    event.preventDefault();
    show(index);
    lightbox.showModal();
    // Focus the photo rather than the first button, so no focus ring shows on the X.
    image.focus();
  });
});

lightbox.querySelector(".lightbox-close").addEventListener("click", () => lightbox.close());
lightbox.querySelector(".lightbox-prev").addEventListener("click", () => show(current - 1));
lightbox.querySelector(".lightbox-next").addEventListener("click", () => show(current + 1));

// A tap on the dark area around the photo (the dialog itself) closes it.
lightbox.addEventListener("click", (event) => {
  if (event.target === lightbox) lightbox.close();
});

document.addEventListener("keydown", (event) => {
  if (!lightbox.open) return;
  if (event.key === "ArrowLeft") show(current - 1);
  if (event.key === "ArrowRight") show(current + 1);
});

// Swipe left or right on a phone.
let touchStart = null;
lightbox.addEventListener("touchstart", (event) => {
  touchStart = event.touches[0].clientX;
}, { passive: true });
lightbox.addEventListener("touchend", (event) => {
  if (touchStart === null) return;
  const distance = event.changedTouches[0].clientX - touchStart;
  if (Math.abs(distance) > 50) show(current + (distance < 0 ? 1 : -1));
  touchStart = null;
});

// No scrolling the page behind while a photo is open.
lightbox.addEventListener("close", () => document.body.classList.remove("no-scroll"));
new MutationObserver(() => {
  document.body.classList.toggle("no-scroll", lightbox.open);
}).observe(lightbox, { attributes: true, attributeFilter: ["open"] });
