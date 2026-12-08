// Run with node tests/hallmatch_form.mjs. No Google account or responses are used.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const pages = [{ title: 'Consent', items: [] }];
const settings = {};
const submit = Symbol('submit');

function item(type) {
  const result = {
    type,
    setTitle(value) { this.title = value; return this; },
    setHelpText(value) { this.help = value; return this; },
    setRequired(value) { this.required = value; return this; },
    setChoiceValues(values) { this.values = values; return this; },
    createChoice(label, destination) { return { label, destination }; },
    setChoices(choices) { this.choices = choices; return this; },
    setGoToPage(destination) { this.previousPageExit = destination; return this; }
  };
  if (type === 'page') {
    result.items = [];
    pages.push(result);
  } else {
    pages.at(-1).items.push(result);
  }
  return result;
}

const form = {
  addPageBreakItem: () => item('page'),
  addSectionHeaderItem: () => item('header'),
  addMultipleChoiceItem: () => item('choice'),
  addTextItem: () => item('text'),
  getEditUrl: () => 'test/edit',
  getPublishedUrl: () => 'test/viewform'
};
for (const name of ['Description', 'CollectEmail', 'LimitOneResponsePerUser', 'AllowResponseEdits',
  'PublishingSummary', 'ShuffleQuestions', 'ProgressBar', 'ShowLinkToRespondAgain', 'ConfirmationMessage']) {
  form['set' + name] = value => { settings[name] = value; return form; };
}
const app = {
  PageNavigationType: { SUBMIT: submit },
  create(title, published) { assert.ok(title); assert.equal(published, false); return form; }
};
const script = readFileSync(new URL('../fieldwork/hallmatch-questionnaire.gs', import.meta.url), 'utf8');
vm.runInNewContext(script + '\ncreateHallMatchForm();', { FormApp: app, Logger: { log() {} } });
assert.equal(settings.CollectEmail, false);
assert.equal(settings.PublishingSummary, false);

// Google Forms applies a break's default exit to the preceding page. A selected
// navigation choice takes priority. Navigation is ignored on the final page.
const paths = [];
function visit(page, path, answers) {
  assert.ok(pages.includes(page) && !path.includes(page.title), 'Unresolved destination or cycle');
  const next = pages[pages.indexOf(page) + 1];
  const routers = page.items.filter(q => q.choices);
  assert.ok(routers.length <= 1);
  if (routers.length) assert.ok(next && routers[0].required, 'Every routing question must take effect');
  const exits = routers[0]?.choices ?? [{ destination: next?.previousPageExit ?? next ?? submit }];
  for (const { label, destination } of exits) {
    const visited = [...path, page.title];
    const selected = label ? [...answers, label] : answers;
    if (destination === submit) paths.push({ visited, selected });
    else visit(destination, visited, selected);
  }
}
visit(pages[0], [], []);
assert.deepEqual(new Set(paths.flatMap(p => p.visited)), new Set(pages.map(p => p.title)));

const custodian = 'Managing hall places';
const referrals = 'Helping applicants find a place';
const decisions = 'Making allocation decisions';
const occupancy = 'Recording beds and residents';
const stock = 'Rooms, beds and occupancy';
const offers = 'Applications, placements and offers';
const own = 'Placements through your role';
const permission = 'Use of your figures';
const byRole = new Map([
  ['Custodian overseeing allocation and occupancy', custodian],
  ['GRC or Guild representative helping or referring applicants', referrals],
  ['Dean of Students’ office handling referrals', referrals],
  ['Dean of Students’ office making allocation decisions', decisions],
  ['Hall staff handling applications and deciding offers', decisions],
  ['Hall staff recording occupancy, arrivals or departures', occupancy],
  ['Other role helping or referring applicants', referrals],
  ['I can provide hall figures only', null],
  ['None of these roles / prefer to finish', null]
]);
for (const { visited, selected } of paths) {
  const [consent, role, figures, further] = selected;
  if (!consent.startsWith('Yes,')) {
    assert.deepEqual(visited, ['Consent']);
    continue;
  }
  if (consent.includes('university-wide')) {
    const expected = ['Consent', 'University admissions'];
    if (role.startsWith('Yes,')) expected.push('University intake');
    assert.deepEqual(visited, expected);
    continue;
  }
  assert.ok(byRole.has(role));
  const expected = ['Consent', 'Your hall and role'];
  if (byRole.get(role)) expected.push(byRole.get(role), 'Your experience');
  if (!role.startsWith('None')) expected.push('Figures you can share');
  if (figures?.startsWith('Rooms,')) expected.push(stock);
  if (figures === 'Applications, placements and bed offers' || further === 'Yes, applications and offers') expected.push(offers);
  if ([figures, further].includes('Only placements through my role')) expected.push(own);
  if ([stock, offers, own].some(section => expected.includes(section))) expected.push(permission);
  assert.deepEqual(visited, expected, selected.join(' / '));
}
console.log('Verified ' + paths.length + ' complete navigation paths in the local Forms model.');
