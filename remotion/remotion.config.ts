import { Config } from "@remotion/cli/config";

// Deterministic, high-quality output to match the Pillow/ffmpeg path.
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setCodec("h264");
Config.setCrf(19);
Config.setPixelFormat("yuv420p");
Config.setConcurrency(1);
Config.setChromiumOpenGlRenderer("swangle");
