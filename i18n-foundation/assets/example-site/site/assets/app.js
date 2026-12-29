(function () {
  var count = 0;
  var add = document.getElementById('add');
  if (add) add.addEventListener('click', function () {
    count += 1;
    document.getElementById('cart').textContent =
      tp('cart.items', count, '{n} wrench in your cart', '{n} wrenches in your cart') + ' ' +
      t('cart.total', 'Total: {amount}', { amount: '$' + 149 * count });
  });
  var f = document.getElementById('f');
  if (f) f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    document.getElementById('status').textContent = t('form.sent', 'Thank you. Your message is on its way.');
  });
})();
