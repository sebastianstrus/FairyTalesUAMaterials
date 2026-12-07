const grid = document.getElementById('item-grid');
const template = document.getElementById('item-template');
const dialog = document.getElementById('preview-dialog');
const video = document.getElementById('preview-video');
const dialogTitle = document.getElementById('preview-title');
const search = document.getElementById('search');
const count = document.getElementById('library-count');
const more = document.getElementById('more');
const toast = document.getElementById('toast');
const pageSize = 24;
let visibleItems = [];
let shown = 0;
let toastTimer;

const items = stories.map(([id, title]) => ({ id, title, number: Number(id.replace(/\D/g, '')) }));
document.getElementById('hero-art').src = 'posts/ua1.jpg';

// Full file URL, e.g. for Buffer
const absolute = path => new URL(path, document.baseURI).href;

function normalize(text) {
  return text.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
}

function showToast(message) {
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 1800);
}

async function copy(text, message) {
  try {
    await navigator.clipboard.writeText(text);
    showToast(message);
  } catch {
    showToast('Could not copy');
  }
}

function mediaCard(item) {
  const card = template.content.cloneNode(true);
  const postURL = `posts/${item.id}.jpg`;
  const reelURL = `reels/${item.id}.mp4`;
  const captionURL = `captions/${item.id}.txt`;
  card.querySelector('img').src = postURL;
  card.querySelector('.number').textContent = `№ ${item.number}`;
  card.querySelector('.title').textContent = item.title;
  const post = card.querySelector('.post-link');
  post.href = postURL;
  post.setAttribute('aria-label', `Download post JPG: ${item.title}`);
  const reel = card.querySelector('.reel-link');
  reel.href = reelURL;
  reel.setAttribute('aria-label', `Download Reel MP4: ${item.title}`);
  card.querySelector('.copy-caption').addEventListener('click', async () => {
    try {
      const response = await fetch(captionURL);
      if (!response.ok) throw new Error(response.status);
      await copy(await response.text(), 'Caption copied');
    } catch {
      showToast('Could not load the caption');
    }
  });
  card.querySelector('.copy-links').addEventListener('click', () =>
    copy(`${absolute(postURL)}\n${absolute(reelURL)}`, 'Post and Reel links copied'));
  const preview = card.querySelector('.preview');
  preview.setAttribute('aria-label', `Preview Reel: ${item.title}`);
  preview.addEventListener('click', () => {
    dialogTitle.textContent = item.title;
    video.poster = postURL;
    video.src = reelURL;
    dialog.showModal();
    video.play().catch(() => {});
  });
  return card;
}

function appendPage() {
  const next = visibleItems.slice(shown, shown + pageSize);
  const cards = document.createDocumentFragment();
  for (const item of next) cards.append(mediaCard(item));
  grid.append(cards);
  shown += next.length;
  more.hidden = shown >= visibleItems.length;
}

function refresh() {
  const query = normalize(search.value);
  visibleItems = items.filter(item => !query ||
    normalize(item.title).includes(query) || String(item.number) === query || item.id === query);
  const n = visibleItems.length;
  count.textContent = n
    ? `${n.toLocaleString('en')} ${n === 1 ? 'post and Reel pair' : 'post and Reel pairs'}`
    : 'No fairy tales match your search.';
  grid.replaceChildren();
  shown = 0;
  appendPage();
}

search.addEventListener('input', refresh);
more.addEventListener('click', appendPage);
dialog.addEventListener('close', () => {
  video.pause();
  video.removeAttribute('src');
  video.removeAttribute('poster');
  video.load();
});
refresh();
