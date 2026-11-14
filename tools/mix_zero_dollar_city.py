import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.sound_designer import SoundDesigner

def mix_zero_dollar_city_test():
    designer = SoundDesigner(duration_sec=20.0, library_root="assets/audio")
    
    # 1. Narration
    designer.set_narration("assets/audio/voiceover/narrator_reference_sample.wav", start_time=0.0)
    
    # 2. Environmental Ambience
    designer.add_ambience("ambience/city/ambience_city_day_bustle.wav", volume_db=-24.0, fade_in=0.4, fade_out=0.6)
    
    # 3. Dynamic Narrative Music
    # Scene 1-4: Playful Pizzicato Comedy Groove (0.0s - 16.2s)
    designer.add_music_track(
        "music/comedy/music_comedy_pizzicato_groove.wav",
        start_time=0.0,
        duration=16.3,
        volume_db=-18.0,
        fade_in=0.5,
        fade_out=0.6
    )
    
    # Scene 5: Pursuit Brass Stabs (16.2s - 20.0s)
    designer.add_music_track(
        "music/transitions/music_transition_pursuit_brass_stabs.wav",
        start_time=16.2,
        duration=3.8,
        volume_db=-15.0,
        fade_in=0.2,
        fade_out=0.5
    )
    
    # 4. Synchronized Sound Effects
    # Walk footsteps (Shot 1)
    for i, t_walk in enumerate([0.4, 1.2, 2.0, 2.8, 3.6]):
        step_id = f"0{(i % 3) + 1}"
        designer.add_sfx(f"sfx/footsteps/footstep_pavement_walk_{step_id}.wav", trigger_time=t_walk, volume_db=-16.0, pan=-0.2)
        
    # Floating Warning Toast (2.2s)
    designer.add_sfx("sfx/ui/smartwatch_notification_toast.wav", trigger_time=2.2, volume_db=-13.0, pan=0.1)
    
    # Smartwatch activation chime (5.8s)
    designer.add_sfx("sfx/ui/chime_positive_bell.wav", trigger_time=5.8, volume_db=-14.0, pan=0.2)
    
    # Cash deduction ping (8.2s)
    designer.add_sfx("sfx/ui/cash_register_coin_ping.wav", trigger_time=8.2, volume_db=-11.0, pan=0.0)
    designer.add_sfx("sfx/reactions/reaction_jaw_drop_wobble.wav", trigger_time=8.25, volume_db=-15.0, pan=0.0)
    
    # Rubber cheek inflation stretch (11.2s)
    designer.add_sfx("sfx/comedy/comedy_rubber_cheek_stretch.wav", trigger_time=11.2, volume_db=-12.0, pan=-0.1)
    
    # Police whistle (16.4s)
    designer.add_sfx("sfx/city/police_enforcement_whistle.wav", trigger_time=16.4, volume_db=-9.0, pan=0.3)
    
    # Sprint dash whoosh (16.8s)
    designer.add_sfx("sfx/movement/character_dash_whoosh.wav", trigger_time=16.8, volume_db=-12.0, pan=0.0)
    
    # Sprint footsteps (16.9s - 20.0s)
    step_toggle = 1
    for t_run in [16.9, 17.2, 17.5, 17.8, 18.1, 18.4, 18.7, 19.0, 19.3, 19.6]:
        designer.add_sfx(f"sfx/footsteps/footstep_sprint_run_0{step_toggle}.wav", trigger_time=t_run, volume_db=-13.0, pan=0.0)
        step_toggle = 2 if step_toggle == 1 else 1
        
    # 5. Render Stems & Master Mix
    outputs = designer.render(output_dir="Output/doc", prefix="ai_duniya_sound_system", ducking_db=-7.0)
    print("\nProduction Sound System successfully executed!")
    return outputs

if __name__ == "__main__":
    mix_zero_dollar_city_test()
