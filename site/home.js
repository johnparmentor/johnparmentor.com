// Preserve bookmarks from the single-page portfolio.
function followBookmark() {
  if (location.hash === '#lab') location.replace('anchorholt.html');
  if (location.hash === '#skills') location.replace('resume.html#skills');
}
followBookmark();
addEventListener('hashchange', followBookmark);
