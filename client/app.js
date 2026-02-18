import { instancePerformance } from './api.js';
const showBtn = document.getElementById('showBtn');
const ipAddress = document.getElementById('ip');
const timePeriod = document.getElementById('timeperiod');
const interval = document.getElementById('intervals');

const ctx = document.getElementById("myChart").getContext("2d");

let chart = new Chart(ctx, {
  type: "line",
  data: {
    labels: [],
    datasets: [{
      label: "CPU Utilization (%)",
      data: [],
      borderWidth: 2,
      tension: 0.3
    }]
  },
  options: {
    responsive: true,
    scales: {
      y: {
        beginAtZero: true
      }
    }
  }
});

function isValidIPv4(ip) {
  const reg =
    /^(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}$/;
  return reg.test(ip.trim());
}

function getIpAddress() {
    const ipAddressVal = ipAddress.value.trim();
    if (!ipAddressVal) {
        alert("Please enter an IP address");
        return null;
    }
    if (!isValidIPv4(ipAddressVal)) {
        alert("Please enter a valid IPv4 address (e.g. 192.168.1.10)");
        return null;
    }
    
    return ipAddressVal;
}

function getTimePeriod() {
    const timePeriodVal = timePeriod.value.trim();
    if (!timePeriodVal) {
        alert('Please enter time period (minutes)');
        return null;
    }
    if (!Number(+timePeriodVal) || Number(timePeriodVal) < 5) {
        alert("Time period must be at least 5 minutes");
        return null;
    }

    return timePeriodVal;
    
}

function getInterval() {
    const intervalVal = interval.value;
    return intervalVal;
}

async function showPerformance(e) {
    e.preventDefault();
    const ipAddressVal = getIpAddress();
    const timePeriodVal = getTimePeriod();
    const intervalVal = getInterval();

    if (ipAddressVal == null || timePeriodVal == null || intervalVal == null) {
        return;
    }
    try {
        showBtn.disabled = true;
        const data = await instancePerformance(ipAddressVal, timePeriodVal, intervalVal);
        console.log("API response:", data);
        
        const cpuData = Array.isArray(data?.cpu) ? data.cpu : [];
        if (cpuData.length === 0) {
        alert("No CPU data returned.");
        return;
        }

        const labels = cpuData.map(p =>
        new Date(p.timestamp).toLocaleTimeString()
        );

        const values = cpuData.map(p => p.value * 100);

        chart.data.labels = labels;
        chart.data.datasets[0].data = values;
        chart.update();

    } catch(err) {
        console.error(err);
        alert("Failed to fetch performance data. Please try again.");
    } finally {
        showBtn.disabled = false;
    }
}

function init() {
    // Event Listeners
    showBtn.addEventListener('click', showPerformance);
}

init();