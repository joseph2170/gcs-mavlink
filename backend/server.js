const express = require('express');
const dgram = require('dgram');
const http = require('http');
const { Server } = require('socket.io');

const app = express();
const server = http.createServer(app);

// Dynamic CORS for production
const io = new Server(server, {
  cors: {
    origin: [
      "http://localhost:3000",
      "https://joseph2170.github.io"
    ],
    methods: ["GET", "POST"]
  }
});

const UDP_PORT = process.env.UDP_PORT || 14551;
const WS_PORT = process.env.PORT || 3001;

app.get('/', (req, res) => res.send('GCS Backend Running'));
app.get('/health', (req, res) => res.json({ status: 'OK', timestamp: new Date().toISOString() }));

// UDP server (will only work in environments that allow UDP)
const udpServer = dgram.createSocket('udp4');
udpServer.on('message', (msg, rinfo) => {
  try {
    const json = JSON.parse(msg.toString());
    const payload = {
      timestamp: Date.now(),
      name: json.name,
      data: json.fields
    };
    console.log('📨 Forwarding telemetry:', payload.name);
    io.emit('telemetry', payload);
  } catch (e) {
    console.error('Invalid JSON from UDP', e);
  }
});

udpServer.bind(UDP_PORT, () => {
  console.log(`UDP server listening on ${UDP_PORT}`);
});

io.on('connection', (socket) => {
  console.log('✅ WS client connected', socket.id);
  socket.on('disconnect', () => console.log('❌ WS client disconnected', socket.id));
});

server.listen(WS_PORT, () => {
  console.log('Backend HTTP+WS listening on', WS_PORT);
});