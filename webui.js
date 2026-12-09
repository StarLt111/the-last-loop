/* The Last Loop - browser front end.
   Every button and every typed command is posted to /api/cmd, which runs it
   through the same dispatch/1 the terminal uses. */
const $ = id => document.getElementById(id);
const log = () => $('log');

function paint(s) {
  $('turn').textContent = 'turn ' + s.turn + '/' + s.limit;
  $('power').textContent = 'power ' + s.power + '/' + s.capacity;
  $('load').textContent = 'load ' + s.load + ' kg';
  $('where').textContent = 'at ' + s.at;
  $('watch').textContent = s.warden ? 'w ' + s.warden + '   s ' + s.scavenger : '';
  $('cmd').disabled = !!s.over;
  $('cmd').placeholder = s.over ? 'the run is over - press new game'
                                : 'drive(l3).  take(wrench).  restore.';
  $('map').textContent = s.map;
  log().classList.toggle('over', !!s.over);
}

function say(text) {
  const box = log();
  box.textContent += (box.textContent ? '\n' : '') + text;
  box.scrollTop = box.scrollHeight;
}

async function go(cmd) {
  say('> ' + cmd);
  const reply = await fetch('api/cmd?c=' + encodeURIComponent(cmd));
  const data = await reply.json();
  if (data.output) say(data.output.replace(/\n+$/, ''));
  if (data.state) paint(data.state);
}

async function newGame() {
  const state = await (await fetch('api/new')).json();
  paint(state);
  say('--- a fresh game ---');
}

function send(event) {
  event.preventDefault();
  const cmd = $('cmd').value.trim();
  if (cmd) { $('cmd').value = ''; go(cmd); }
  return false;
}

fetch('api/state').then(r => r.json()).then(paint);
