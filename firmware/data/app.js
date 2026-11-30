'use strict';

const $ = id => document.getElementById(id);
let sending = false;
let awaiting = null;
let awaitingCommand = null;
let enabled = false;

const buttons = [...document.querySelectorAll('[data-command], #apply')];
const commandLabels = {
  start: 'arranque',
  stop: 'parada',
  left: 'selección de dirección izquierda',
  right: 'selección de dirección derecha',
  setpoint: 'actualización de la consigna de frecuencia'
};

function text(id, value) {
  $(id).textContent = value;
}

function controls(on) {
  enabled = on;
  buttons.forEach(button => {
    button.disabled = !on || sending || awaiting !== null;
  });
  $('value').disabled = !on || sending || awaiting !== null;
}

function directionLabel(direction) {
  if (direction === 1) return 'Izquierda';
  if (direction === 2) return 'Derecha';
  return 'Sin seleccionar';
}

function resultLabel(result) {
  const labels = {
    1: 'Aceptada por el PLC (lógica)',
    2: 'Rechazada: permiso local ausente',
    3: 'Rechazada: frecuencia fuera de rango',
    4: 'Rechazada: comando desconocido',
    5: 'Rechazada: seleccione dirección antes de arrancar',
    6: 'Rechazada: comando presente al iniciar el PLC; se ignoró sin ejecutarlo'
  };
  return labels[result] || 'Sin resultado registrado';
}

function unavailable() {
  text('connection', 'Sin datos actuales');
  $('connection').className = 'bad';
  for (const id of ['state', 'direction', 'frequency', 'drive-binding', 'alarm',
    'inputs', 'ack', 'result', 'latency', 'age']) {
    text(id, '—');
  }
  text('permission', 'Control bloqueado: comunicación no válida.');
  controls(false);
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    cache: 'no-store',
    signal: AbortSignal.timeout(4000),
    ...options
  });
  let data;
  try {
    data = await response.json();
  } catch {
    throw Error('Respuesta no válida');
  }
  if (!response.ok) throw Error(data.error || `HTTP ${response.status}`);
  return data;
}

async function refresh() {
  try {
    const data = await request('/api/status');
    if (!data.connected || !data.plc_live) {
      unavailable();
      return;
    }

    text('connection', 'PLC en línea');
    $('connection').className = 'ok';
    text('state', data.running ? 'Marcha lógica activa' : 'Detenido en PLC');
    text('direction', directionLabel(data.direction));
    text('frequency', `${data.frequency_hz.toFixed(1)} Hz`);
    text('drive-binding', data.drive_io_binding_enabled
      ? 'Vinculación PLC declarada como habilitada; requiere validación física'
      : 'Vinculación física al V20 no configurada; salidas físicas deshabilitadas');
    text('alarm', data.alarm ? 'Timeout de heartbeat' : 'Sin alarma de heartbeat');
    text('inputs', data.inputs & 1 ? 'Permiso local simulado: activo' : 'Permiso local simulado: inactivo');
    text('ack', `ID ${data.ack_id}`);
    text('result', resultLabel(data.result));
    text('latency', `${data.latency_ms} ms`);
    text('age', `${data.age_ms} ms`);

    if (awaiting !== null && data.ack_id === awaiting
        && Number.isInteger(data.result) && data.result !== 0) {
      if (data.result === 1) {
        text('feedback', `El PLC aceptó la solicitud (${commandLabels[awaitingCommand]}). Esto no confirma movimiento físico.`);
      } else {
        text('feedback', resultLabel(data.result));
      }
      awaiting = null;
      awaitingCommand = null;
    }
    if (data.uncertain) {
      text('feedback', 'Resultado incierto: verifique localmente antes de continuar. No reenvíe el comando.');
    } else if (data.pending_id && awaiting === null) {
      text('feedback', `Esperando confirmación del PLC para el ID ${data.pending_id}.`);
    }

    if (data.commands_enabled) {
      text('permission', 'Control habilitado: PLC en línea y permiso local activo.');
    } else {
      text('permission', 'Control bloqueado: revise permiso local, comunicación o confirmación pendiente.');
    }
    controls(data.commands_enabled);
  } catch {
    unavailable();
  } finally {
    setTimeout(refresh, 750);
  }
}

async function send(command, value) {
  if (!enabled || sending || awaiting !== null) return;
  sending = true;
  controls(false);
  text('feedback', 'Enviando solicitud…');
  try {
    const data = await request('/api/commands', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-HMI-Request': '1'
      },
      body: JSON.stringify({command, ...(value === undefined ? {} : {value})})
    });
    awaiting = data.id;
    awaitingCommand = command;
    text('feedback', `Solicitud ${data.id} pendiente de confirmación del PLC.`);
  } catch (error) {
    text('feedback', `${error.message}. Verifique el estado antes de intentar otra operación.`);
  } finally {
    sending = false;
    controls(false);
  }
}

document.querySelectorAll('[data-command]').forEach(button => {
  button.addEventListener('click', () => send(button.dataset.command));
});
$('setpoint').addEventListener('submit', event => {
  event.preventDefault();
  if (event.target.reportValidity()) send('setpoint', Number($('value').value));
});

controls(false);
refresh();
