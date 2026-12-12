// Eases each section in as it scrolls into view. Without this script, or for people
// who prefer reduced motion, sections simply show.

if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const sections = document.querySelectorAll("main .section");
  document.documentElement.classList.add("reveal");
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add("shown");
        observer.unobserve(entry.target);
      }
    }
  }, { rootMargin: "0px 0px -10% 0px" });
  sections.forEach((section) => observer.observe(section));
}
