/* Translate helper for script strings. Load it before any script that shows text.
 *
 *   t('cart.empty', 'Your cart is empty')
 *   t('cart.total', 'Total: {amount}', { amount: '49' })
 *   tp('cart.items', n, '{n} item', '{n} items')
 *
 * The second argument is the source-language text. It is the fallback when the page
 * has no translation for the id, and it is what the string extractor reads.
 * Translations come from window.L10N_STRINGS, which the locale build writes into
 * each page as { "id": "text" }. Plural ids end in .zero .one .two .few .many .other,
 * picked with Intl.PluralRules for the language of the page.
 */
(function (w) {
  var S = w.L10N_STRINGS || {};
  var lang = document.documentElement.lang || 'en';
  var rules = (w.Intl && Intl.PluralRules) ? new Intl.PluralRules(lang) : null;

  function fill(s, vars) {
    return String(s).replace(/\{(\w+)\}/g, function (m, k) {
      return vars && Object.prototype.hasOwnProperty.call(vars, k) ? vars[k] : m;
    });
  }

  w.t = function (id, fallback, vars) {
    return fill(S[id] != null ? S[id] : fallback, vars);
  };

  w.tp = function (id, n, one, other, vars) {
    var cat = rules ? rules.select(n) : (n === 1 ? 'one' : 'other');
    var s = S[id + '.' + cat];
    if (s == null) s = S[id + '.other'];
    if (s == null) s = (n === 1 ? one : other);
    var v = { n: n };
    for (var k in vars || {}) v[k] = vars[k];
    return fill(s, v);
  };
})(window);
