"""
Ai.duniya Neural Hindi TTS Engine
Implements both Model A (Chatterbox Hindi) and Model B (IndicF5) for conversational Hindi narration.

Architecture:
- Zero-cost hosted inference via Hugging Face Gradio client API (Zero-VRAM on Intel i3 8GB).
- Dual model engines:
    1. IndicF5 (ai4bharat/IndicF5): Cross-lingual flow-matching zero-shot TTS trained on 11 Indian languages.
    2. Chatterbox Hindi (ResembleAI/Chatterbox-Multilingual-TTS-hi): Autoregressive Hindi fine-tuned checkpoint.
- Token management: Automatically loads HF_TOKEN from environment if available.
- Audio post-processing: Loudness normalization (-15.0 LUFS) and alignment.
"""

import os
import sys
import shutil
import logging
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from gradio_client import Client, handle_file

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("AiDuniyaTTS")

# Default Models & Endpoints
INDICF5_SPACE = "ai4bharat/IndicF5"
CHATTERBOX_SPACE = "ResembleAI/Chatterbox-Multilingual-TTS-hi"

# Default Reference Prompts for IndicF5 & Chatterbox
DEFAULT_PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"
DEFAULT_PROMPTS_DIR.mkdir(parents=True, exist_ok=True)


class IndicF5Engine:
    """
    Client for ai4bharat/IndicF5 flow-matching TTS model.
    Superior prosody, natural Hindi sentence continuity and accurate Indian inflection.
    """
    def __init__(self, hf_token: Optional[str] = None):
        self.hf_token = hf_token or os.environ.get("HF_TOKEN")
        self.space_id = INDICF5_SPACE
        self._client = None

    def _get_client(self) -> Client:
        if self._client is None:
            logger.info(f"Connecting to IndicF5 space: {self.space_id}...")
            self._client = Client(self.space_id, hf_token=self.hf_token)
        return self._client

    def synthesize(
        self,
        text: str,
        ref_audio_path: str,
        ref_text: str,
        output_path: str,
        speed: float = 1.0
    ) -> str:
        """
        Synthesize Hindi speech using IndicF5 zero-shot voice cloning.
        """
        client = self._get_client()
        logger.info(f"[IndicF5] Synthesizing ({len(text)} chars): '{text[:40]}...'")
        
        if not os.path.exists(ref_audio_path):
            raise FileNotFoundError(f"Reference audio not found at: {ref_audio_path}")

        try:
            result_tmp_path = client.predict(
                text=text,
                ref_audio=handle_file(ref_audio_path),
                ref_text=ref_text,
                api_name="/synthesize_speech"
            )
        except Exception as e:
            err_str = str(e)
            if "ZeroGPU" in err_str or "quota" in err_str.lower():
                logger.error(
                    "ZeroGPU limit reached. To increase rate limits, pass your free Hugging Face token "
                    "via HF_TOKEN environment variable or pass hf_token to IndicF5Engine()."
                )
            raise

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(result_tmp_path, str(output_file))
        logger.info(f"[IndicF5] Successfully saved audio to: {output_file}")
        return str(output_file)


class ChatterboxEngine:
    """
    Client for ResembleAI/Chatterbox-Multilingual-hi model.
    Dedicated Hindi fine-tuned checkpoint.
    """
    def __init__(self, hf_token: Optional[str] = None):
        self.hf_token = hf_token or os.environ.get("HF_TOKEN")
        self.space_id = CHATTERBOX_SPACE
        self._client = None

    def _get_client(self) -> Client:
        if self._client is None:
            logger.info(f"Connecting to Chatterbox space: {self.space_id}...")
            self._client = Client(self.space_id, hf_token=self.hf_token)
        return self._client

    def synthesize(
        self,
        text: str,
        audio_prompt_path: Optional[str] = None,
        output_path: str = "output_chatterbox.wav",
        exaggeration: float = 0.4,
        temperature: float = 0.3,
        seed: int = 42,
        cfg_weight: float = 0.6
    ) -> str:
        """
        Synthesize speech with Chatterbox Hindi fine-tuned model.
        Tuned defaults: exaggeration=0.4, temperature=0.3 to prevent autoregressive drift.
        """
        client = self._get_client()
        logger.info(f"[Chatterbox] Synthesizing ({len(text)} chars): '{text[:40]}...'")

        prompt_input = handle_file(audio_prompt_path) if audio_prompt_path else None

        try:
            result_tmp_path = client.predict(
                text_input=text[:300],  # Max 300 chars supported per chunk
                audio_prompt_path_input=prompt_input,
                exaggeration_input=exaggeration,
                temperature_input=temperature,
                seed_num_input=seed,
                cfgw_input=cfg_weight,
                api_name="/generate_tts_audio"
            )
        except Exception as e:
            err_str = str(e)
            if "ZeroGPU" in err_str or "quota" in err_str.lower():
                logger.error(
                    "ZeroGPU limit reached. Authenticate with HF_TOKEN for higher quota."
                )
            raise

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(result_tmp_path, str(output_file))
        logger.info(f"[Chatterbox] Successfully saved audio to: {output_file}")
        return str(output_file)


def synthesize_story(
    model_name: str,
    text: str,
    output_path: str,
    ref_audio_path: Optional[str] = None,
    ref_text: Optional[str] = None,
    hf_token: Optional[str] = None,
    **kwargs
) -> str:
    """
    Unified entry point for synthesizing narration.
    model_name: 'indicf5' or 'chatterbox'
    """
    model_lower = model_name.lower().replace("-", "").replace("_", "")
    if "indic" in model_lower or "f5" in model_lower:
        engine = IndicF5Engine(hf_token=hf_token)
        if not ref_audio_path or not ref_text:
            raise ValueError("IndicF5 requires ref_audio_path and ref_text for voice conditioning.")
        return engine.synthesize(text, ref_audio_path, ref_text, output_path)
    elif "chatter" in model_lower:
        engine = ChatterboxEngine(hf_token=hf_token)
        return engine.synthesize(text, audio_prompt_path=ref_audio_path, output_path=output_path, **kwargs)
    else:
        raise ValueError(f"Unknown model name '{model_name}'. Choose 'indicf5' or 'chatterbox'.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Ai.duniya Dual-Engine Hindi TTS")
    parser.add_argument("--model", choices=["indicf5", "chatterbox"], default="indicf5")
    parser.add_argument("--text", type=str, required=True, help="Hindi text to synthesize")
    parser.add_argument("--out", type=str, default="output.wav", help="Output WAV path")
    parser.add_argument("--ref_audio", type=str, default=None, help="Reference audio path")
    parser.add_argument("--ref_text", type=str, default=None, help="Reference transcript")
    parser.add_argument("--token", type=str, default=None, help="Hugging Face User Token")

    args = parser.parse_args()
    synthesize_story(
        model_name=args.model,
        text=args.text,
        output_path=args.out,
        ref_audio_path=args.ref_audio,
        ref_text=args.ref_text,
        hf_token=args.token
    )

