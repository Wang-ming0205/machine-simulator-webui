async function fetchJSON(url, opts) {
    const res = await fetch(url, opts);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
}


async function refresh() {
    try {
        const [sensors, status] = await Promise.all([
            fetchJSON('/api/sensors'),
            fetchJSON('/api/status')
        ]);


        for (const k of ['temp_in','temp_out','pressure_in','pressure_out','flow_rate']) {
            const el = document.getElementById(k);
            if (el) el.textContent = sensors[k].toFixed(2);
        }
        const t = status.targets;
        document.getElementById('targets').textContent = `temp_out=${t.temp_out.toFixed(1)}, flow_rate=${t.flow_rate.toFixed(1)}`;
    } catch (e) {
        console.error(e);
    }
}


setInterval(refresh, 800);
refresh();


// control form
const form = document.getElementById('controlForm');
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const temp = document.getElementById('sp_temp').value;
    const flow = document.getElementById('sp_flow').value;

    const payload = {};
    if (temp) payload.temp_out = Number(temp);
    if (flow) payload.flow_rate = Number(flow);

    try {
        const data = await fetchJSON('/api/control', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        document.getElementById('msg').textContent = `已更新: temp_out=${data.targets.temp_out}, flow_rate=${data.targets.flow_rate}`;
    } catch (e) {
        document.getElementById('msg').textContent = `錯誤: ${e.message}`;
    }
});