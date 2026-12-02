import { Config } from '@remotion/cli/config';

Config.setEntryPoint('./src/index.ts');
Config.setBrowserExecutable('/usr/bin/google-chrome');
Config.setChromeMode('chrome-for-testing');
Config.setConcurrency(1);
Config.setVideoImageFormat('jpeg');
Config.setPixelFormat('yuv420p');
Config.setOverwriteOutput(true);
