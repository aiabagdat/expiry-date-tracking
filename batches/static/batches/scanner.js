// Barcode scanning shared by the application and the proof of concept.
"use strict";

const Scanner = (() => {
  const CONFIRMATIONS = 2;

  function copyOf(canvas, scale) {
    const copy = document.createElement("canvas");
    copy.width = Math.round(canvas.width * scale);
    copy.height = Math.round(canvas.height * scale);
    const context = copy.getContext("2d", { willReadFrequently: true });
    context.imageSmoothingQuality = "high";
    context.drawImage(canvas, 0, 0, copy.width, copy.height);
    return copy;
  }

  // Averages each pixel with its neighbours in one direction.
  function boxBlur(input, width, height, radius, step, lineStep, length, lines) {
    const output = new Float32Array(input.length);
    for (let line = 0; line < lines; line++) {
      const start = line * lineStep;
      let sum = 0;
      let count = 0;
      for (let i = 0; i < Math.min(radius, length); i++) { sum += input[start + i * step]; count++; }
      for (let i = 0; i < length; i++) {
        if (i + radius < length) { sum += input[start + (i + radius) * step]; count++; }
        if (i - radius - 1 >= 0) { sum -= input[start + (i - radius - 1) * step]; count--; }
        output[start + i * step] = sum / count;
      }
    }
    return output;
  }

  // Makes the edges of a blurred code stronger. Safari does not support canvas filters,
  // so the calculation is done on the pixels.
  function sharpened(canvas, amount = 3, radius = 3) {
    const copy = copyOf(canvas, 1);
    const { width, height } = copy;
    const context = copy.getContext("2d");
    const image = context.getImageData(0, 0, width, height);
    const grey = new Float32Array(width * height);
    for (let i = 0; i < grey.length; i++) {
      const p = i * 4;
      grey[i] = 0.299 * image.data[p] + 0.587 * image.data[p + 1] + 0.114 * image.data[p + 2];
    }
    let blurred = grey;
    for (let pass = 0; pass < 2; pass++) {
      blurred = boxBlur(blurred, width, height, radius, 1, width, width, height);
      blurred = boxBlur(blurred, width, height, radius, width, 1, height, width);
    }
    for (let i = 0; i < grey.length; i++) {
      const value = grey[i] + amount * (grey[i] - blurred[i]);
      image.data[i * 4] = image.data[i * 4 + 1] = image.data[i * 4 + 2] = value;
    }
    context.putImageData(image, 0, 0);
    return copy;
  }

  const PREPARATIONS = [
    (canvas) => canvas,
    (canvas) => copyOf(canvas, 0.5), // averages the noise of a dark frame
    (canvas) => sharpened(canvas), // restores the edges of a blurred frame
  ];

  // Tries the original frame first and then the prepared copies.
  async function readFrame(canvas, read) {
    for (const prepare of PREPARATIONS) {
      const text = await read(prepare(canvas));
      if (text) return text;
    }
    return null;
  }

  // Accepts a code only after it was read in two different frames.
  function createConfirmer(needed = CONFIRMATIONS) {
    const counts = new Map();
    return (text) => {
      if (!text) return null;
      counts.set(text, (counts.get(text) || 0) + 1);
      return counts.get(text) >= needed ? text : null;
    };
  }

  function prepareLibrary(folder) {
    return ZXingWASM.prepareZXingModule({
      overrides: { locateFile: (name) => folder + name },
      fireImmediately: true,
    });
  }

  async function readWithWasm(canvas) {
    const image = canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height);
    const results = await ZXingWASM.readBarcodes(image, {
      formats: ["EAN13", "EAN8", "UPCA"], tryHarder: true,
    });
    const valid = results.find((result) => result.isValid);
    return valid ? valid.text : null;
  }

  // Opens the back camera and returns the confirmed code, or null when stopped.
  async function scan(video, signal) {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "environment", width: { ideal: 1280 }, height: { ideal: 720 } },
    });
    try {
      video.srcObject = stream;
      await video.play();
      const canvas = document.createElement("canvas");
      const confirm = createConfirmer();
      while (!signal.aborted) {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        if (canvas.width) {
          canvas.getContext("2d", { willReadFrequently: true }).drawImage(video, 0, 0);
          const code = confirm(await readFrame(canvas, readWithWasm));
          if (code) return code;
        }
        await new Promise((resolve) => setTimeout(resolve, 50));
      }
      return null;
    } finally {
      stream.getTracks().forEach((track) => track.stop());
      video.srcObject = null;
    }
  }

  return { createConfirmer, prepareLibrary, readFrame, readWithWasm, scan };
})();
