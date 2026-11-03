(function () {
  const root = document.querySelector(".shorts");
  if (!root) return;

  const track = root.querySelector(".shorts-track");
  const controls = root.querySelector(".shorts-controls");
  const toggle = root.querySelector(".shorts-toggle");
  const count = root.querySelector(".shorts-count");
  const previewing = ["localhost", "127.0.0.1"].includes(location.hostname);

  const cards = [...track.querySelectorAll(".short")].filter((card) => {
    card.hidden = !previewing && Date.parse(card.dataset.publish) > Date.now();
    return !card.hidden;
  });
  if (!cards.length) {
    root.hidden = true;
    return;
  }

  const videos = cards.map((card) => card.querySelector("video"));
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let active = 0;
  let paused = reduced;
  let visible = false;
  let holding = false;
  let scrollTimer;

  function sync() {
    videos.forEach((video, i) => {
      const current = i === active;
      cards[i].classList.toggle("is-active", current);
      if (!current || paused || !visible) {
        video.pause();
        return;
      }
      video.play().catch(() => setPaused(true));
    });
    count.textContent = `${active + 1} / ${cards.length}`;
    toggle.setAttribute("aria-label", paused ? "Play the Shorts" : "Pause the Shorts");
    toggle.classList.toggle("is-paused", paused);
  }

  function setPaused(value) {
    if (paused === value) return;
    paused = value;
    sync();
  }

  function show(index, moveTrack = true) {
    const next = (index + cards.length) % cards.length;
    if (next !== active) videos[active].currentTime = 0;
    active = next;
    if (moveTrack) {
      const card = cards[active];
      track.scrollTo({
        left: card.offsetLeft - (track.clientWidth - card.offsetWidth) / 2,
        behavior: reduced ? "auto" : "smooth",
      });
    }
    sync();
  }

  videos.forEach((video) => {
    video.addEventListener("ended", () => {
      if (holding || cards.length < 2) {
        video.currentTime = 0;
        sync();
      } else {
        show(active + 1);
      }
    });
  });

  root.querySelector(".shorts-prev").addEventListener("click", () => show(active - 1));
  root.querySelector(".shorts-next").addEventListener("click", () => show(active + 1));
  toggle.addEventListener("click", () => setPaused(!paused));

  track.addEventListener("mouseenter", () => { holding = true; });
  track.addEventListener("mouseleave", () => { holding = false; });
  track.addEventListener("focusin", () => { holding = true; });
  track.addEventListener("focusout", () => { holding = false; });

  // Dopo uno scorrimento a mano, attiva la scheda più vicina al centro.
  track.addEventListener("scroll", () => {
    clearTimeout(scrollTimer);
    scrollTimer = setTimeout(() => {
      const middle = track.scrollLeft + track.clientWidth / 2;
      const distance = (card) => Math.abs(card.offsetLeft + card.offsetWidth / 2 - middle);
      const closest = cards.reduce((best, card, i) => (distance(card) < distance(cards[best]) ? i : best), 0);
      if (closest !== active) show(closest, false);
    }, 120);
  });

  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    sync();
  }, { threshold: 0.4 }).observe(track);

  controls.hidden = cards.length < 2 && reduced;
  root.querySelector(".shorts-prev").hidden = cards.length < 2;
  root.querySelector(".shorts-next").hidden = cards.length < 2;
  count.hidden = cards.length < 2;
  sync();
})();
