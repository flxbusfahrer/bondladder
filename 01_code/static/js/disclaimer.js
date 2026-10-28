// Shows the "not investment or tax advice" notice every time the ladder page opens.
// showModal() makes the rest of the page inert until the user confirms; Esc does not close it.
(function () {
  var dialog = document.getElementById("disclaimer");
  if (!dialog) return;
  if (typeof dialog.showModal !== "function") { dialog.setAttribute("open", ""); return; }  // old browsers: inline
  dialog.addEventListener("cancel", function (event) { event.preventDefault(); });
  dialog.showModal();
})();
