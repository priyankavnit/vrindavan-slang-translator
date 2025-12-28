const express = require('express');
const cors = require('cors');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());
app.use(express.static('public'));

// Translation endpoint
app.post('/translate', (req, res) => {
  const { text, from, to } = req.body;
  // Basic translation logic placeholder
  res.json({ translation: `Translated: ${text}` });
});

// Guide endpoints
app.get('/guide/places', (req, res) => {
  res.json([
    { name: 'Krishna Janmabhoomi', description: 'Birthplace of Lord Krishna' },
    { name: 'Banke Bihari Temple', description: 'Famous Krishna temple' }
  ]);
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
