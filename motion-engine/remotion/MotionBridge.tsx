import React, { useEffect, useRef } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig, Video, OffthreadVideo } from 'remotion';

export interface MotionVideoLayerProps {
  /** Path to rendered motion mp4 or webm file */
  src: string;
  startFrame?: number;
  durationInFrames?: number;
  volume?: number;
  style?: React.CSSProperties;
  transparent?: boolean;
}

/**
 * Pre-rendered Motion Studio layer that synchronizes seamlessly with Remotion timeline.
 */
export const MotionVideoLayer: React.FC<MotionVideoLayerProps> = ({
  src,
  startFrame = 0,
  volume = 1,
  style = {},
  transparent = false
}) => {
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', ...style }}>
      <OffthreadVideo
        src={src}
        startFrom={startFrame}
        volume={volume}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'contain',
          backgroundColor: transparent ? 'transparent' : undefined
        }}
      />
    </AbsoluteFill>
  );
};

export interface MotionIframeBridgeProps {
  /** URL or relative path to the Motion Studio HTML template or project */
  htmlUrl: string;
  width?: number;
  height?: number;
  style?: React.CSSProperties;
}

/**
 * Live HTML Motion Bridge for Remotion Studio.
 * Drives window.OPENER in real-time by posting frame synchronization events.
 */
export const MotionIframeBridge: React.FC<MotionIframeBridgeProps> = ({
  htmlUrl,
  width = 1920,
  height = 1080,
  style = {}
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const iframeRef = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    const iframe = iframeRef.current;
    if (!iframe || !iframe.contentWindow) return;

    const currentTime = frame / fps;
    try {
      // Seek deterministic timeline via postMessage or direct DOM access if same-origin
      iframe.contentWindow.postMessage({ type: 'MOTION_SEEK', time: currentTime }, '*');

      const opener = (iframe.contentWindow as any).OPENER;
      if (opener && typeof opener.seek === 'function') {
        opener.seek(currentTime);
      }
    } catch {}
  }, [frame, fps]);

  return (
    <AbsoluteFill style={{ overflow: 'hidden', ...style }}>
      <iframe
        ref={iframeRef}
        src={htmlUrl}
        title="Motion Studio Bridge"
        style={{
          width: `${width}px`,
          height: `${height}px`,
          border: 'none',
          transformOrigin: '0 0',
          pointerEvents: 'none'
        }}
      />
    </AbsoluteFill>
  );
};

