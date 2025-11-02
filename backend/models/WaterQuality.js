const mongoose = require('mongoose');

const waterQualitySchema = new mongoose.Schema({
  temperature: {
    type: Number,
    required: true
  },
  turbidity: {
    type: Number,
    required: true
  },
  ph: {
    type: Number,
    required: true
  },
  who_status: {
    type: String,
    enum: ['Safe', 'Moderate', 'Unsafe'],
    required: true
  },
  reason: {
    type: String
  },
  timestamp: {
    type: Date,
    default: Date.now
  }
});

module.exports = mongoose.model('WaterQuality', waterQualitySchema);