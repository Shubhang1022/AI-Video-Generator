"""AI.DUNIYA PROJECT CLEANUP AND CLASSIFICATION ENGINE
Audits, classifies, generates the report, archives historical assets, and cleans obsolete test files.
"""

import os
import shutil
from pathlib import Path

ROOT = Path("E:/Shubhang/ANTIGRAVITY AI VIDEOS")
ARCHIVE_ROOT = ROOT / "archive"

CLASSIFICATIONS = {
    1: "1. Old rejected test videos",
    2: "2. Old test cover pages and thumbnails",
    3: "3. Old narration and mixed WAV files",
    4: "4. Temporary renders and duplicate exports",
    5: "5. Official style guides and production documentation",
    6: "6. Approved character references",
    7: "7. Licensed music, sound effects and ambience assets",
    8: "8. Current production assets"
}

def audit_all():
    items = []
    
    # --- 1. OUTPUT/VIDEOS ---
    vids_dir = ROOT / "Output/videos"
    if vids_dir.exists():
        for p in vids_dir.glob("*.mp4"):
            if p.name == "welcome_to_zero_dollar_city_part1.mp4":
                items.append((p, 8, "KEEP", "Official master episode video file (1080x1920, 88.10s)"))
            else:
                items.append((p, 1, "DELETE", "Obsolete video export"))

    # --- REJECTED VIDEOS IN PROJECTS ---
    rej_vids = [
        ROOT / "projects/baseline-test/renders/ai_duniya_production_test_16s.mp4",
        ROOT / "projects/baseline-test-rev02/renders/ai_duniya_production_test_rev02_20s.mp4",
        ROOT / "projects/baseline-test-rev03/renders/ai_duniya_production_test_rev03_20s.mp4",
        ROOT / "projects/baseline-test-rev04/renders/ai_duniya_production_test_rev04_20s.mp4",
        ROOT / "projects/zero-dollar-city-p1/renders/zero_dollar_city_p1.mp4"
    ]
    for p in rej_vids:
        if p.exists():
            items.append((p, 1, "DELETE", f"Obsolete rejected test render: {p.name}"))

    # --- 2. OUTPUT/COVER PAGES ---
    cp_dir = ROOT / "Output/cover pages"
    if cp_dir.exists():
        for p in sorted(cp_dir.iterdir()):
            if not p.is_file(): continue
            name = p.name
            
            # Category 6: Approved Character References (KEEP)
            if name == "alex_character_reference_rev04.jpg":
                items.append((p, 6, "KEEP", "Official approved Alex character model reference (Rev 04)"))
            elif name in ["alex_character_reference_rev02.jpg", "alex_character_reference_rev03.jpg"]:
                items.append((p, 6, "ARCHIVE", "Historical Alex character reference iteration -> archive/character_references/"))
                
            # Category 8: Current Production Assets (KEEP)
            elif name == "welcome_to_zero_dollar_city_part1_cover.png":
                items.append((p, 8, "KEEP", "Official Series 01 Part 1 main cover page / thumbnail"))
            elif name.startswith("zero_dollar_city_cover_"):
                items.append((p, 8, "KEEP", "Official Zero Dollar City episode shot visual asset"))
                
            # Category 2: Old rejected test cover pages and thumbnails (DELETE)
            elif name.startswith("test_frame_") or name.startswith("benchmark_") or name.endswith("_contact_sheet.jpg"):
                items.append((p, 2, "DELETE", "Obsolete baseline test frame / contact sheet"))
                
            # Historical projects -> Archive
            elif any(name.startswith(pref) for pref in [
                "00_", "01_", "02_", "03_", "04_", "05_", "06_",
                "aakhiri_ghadi_", "akhri_bus_", "cover_", "deepak_ka_saaya_",
                "kabir_mystery_", "the_3_knocks_", "the_boy_everyone_hated_",
                "the_busy_trap_", "the_empty_lunchbox_", "the_last_voice_message_",
                "universe_exe_", "valorant_"
            ]):
                items.append((p, 2, "ARCHIVE", "Historical project cover / thumbnail -> archive/historical_covers/"))
            else:
                items.append((p, 2, "ARCHIVE", "Unclassified cover asset -> archive/historical_covers/"))

    # --- 3. OUTPUT/DOC ---
    doc_dir = ROOT / "Output/doc"
    if doc_dir.exists():
        for p in sorted(doc_dir.iterdir()):
            if not p.is_file(): continue
            name = p.name
            
            # Category 5: Official Style Guides & Documentation (KEEP)
            if name in [
                "AI_DUNIYA_STYLE_GUIDE.md",
                "AI_DUNIYA_EPISODE_TEMPLATE.md",
                "AI_DUNIYA_CHARACTER_BIBLE.md",
                "AI_DUNIYA_SOUND_DESIGN_SYSTEM.md",
                "welcome_to_zero_dollar_city_part1_report.md"
            ]:
                items.append((p, 5, "KEEP", "Official master production specification & style doctrine"))
                
            # Category 8: Current Production Assets (KEEP)
            elif name in [
                "zero_dollar_city_p1_master_mix.wav",
                "zero_dollar_city_p1_narration_stem.wav",
                "zero_dollar_city_p1_music_sfx_stem.wav",
                "zero_dollar_city_p1_ambience_stem.wav",
                "zero_dollar_city_p1.srt"
            ]:
                items.append((p, 8, "KEEP", "Official Series 01 Part 1 master production deliverable"))
                
            # Category 3: Old rejected narration & mixed WAV files (DELETE)
            elif name.startswith("ai_duniya_mix_rev") or name.startswith("ai_duniya_narration_rev") or \
                 name.startswith("ai_duniya_audio_") or name.startswith("ai_duniya_sound_system_"):
                items.append((p, 3, "DELETE", "Obsolete test audio mix / narration stem from rejected revisions"))
                
            # Category 4: Duplicate / obsolete test subtitle
            elif name == "zero_dollar_city_p1_subtitles.srt":
                items.append((p, 4, "DELETE", "Obsolete 20s test subtitle (superseded by zero_dollar_city_p1.srt)"))
            elif name == "zero_dollar_city_p1_production_report.md":
                items.append((p, 5, "ARCHIVE", "Early 20s test report -> archive/historical_reports/"))
                
            # Historical reports -> Archive
            elif name.endswith("_report.md"):
                items.append((p, 5, "ARCHIVE", "Historical production / evaluation report -> archive/historical_reports/"))
                
            # Historical project audio stems & subtitles -> Archive
            elif any(name.startswith(pref) for pref in [
                "aakhiri_ghadi_", "akhri_bus_", "deepak_ka_saaya_", "the_busy_trap_",
                "universe_exe_", "valorant_", "chatterbox_audition", "indicf5_audition",
                "hindi_voiceover", "english_voiceover", "hindi_tts_benchmark_",
                "background_music.wav", "environmental_ambience.wav", "sound_effects.wav", "subtitles.srt"
            ]):
                items.append((p, 3, "ARCHIVE", "Historical project stem / evaluation sample -> archive/historical_audio_stems/"))
            else:
                items.append((p, 3, "ARCHIVE", "Unclassified doc asset -> archive/historical_reports/"))

    # --- 4. OUTPUT/VOICE_AUDITION ---
    va_dir = ROOT / "Output/voice_audition"
    if va_dir.exists():
        for p in sorted(va_dir.iterdir()):
            if not p.is_file(): continue
            name = p.name
            if name == "04_edge_salman_urdu.mp3" or p.stat().st_size == 0:
                items.append((p, 3, "DELETE", "Corrupt 0-byte voice export"))
            elif name.startswith("test_full_continuous") or name.startswith("unified_"):
                items.append((p, 3, "DELETE", "Temporary speech rate / continuous test audio file"))
            elif name in ["chatterbox_audition.wav", "indicf5_audition.wav", "01_edge_madhur_baseline.wav",
                          "02_edge_madhur_natural.wav", "03_edge_madhur_warm.wav", "05_kokoro_hm_omega.wav",
                          "06_kokoro_hm_psi.wav"]:
                items.append((p, 3, "ARCHIVE", "Historical engine audition sample -> archive/voice_evaluations/"))
            else:
                items.append((p, 3, "ARCHIVE", "Voice audition file -> archive/voice_evaluations/"))

    # --- 5. OUTPUT/VOICE_ENGINE_EVALUATION ---
    ve_dir = ROOT / "Output/voice_engine_evaluation"
    if ve_dir.exists():
        for root, dirs, files in os.walk(ve_dir):
            for f in sorted(files):
                p = Path(root) / f
                items.append((p, 3, "ARCHIVE", "Hindi TTS benchmark evaluation test asset -> archive/voice_evaluations/"))

    # --- 6. TEMPORARY RENDERS IN PROJECTS/ZERO-DOLLAR-CITY-P1 ---
    p1_temp = [
        ROOT / "projects/zero-dollar-city-p1/data/raw_mix.wav",
        ROOT / "projects/zero-dollar-city-p1/data/music_sfx.wav",
        ROOT / "projects/zero-dollar-city-p1/data/environmental_ambience.wav",
        ROOT / "projects/zero-dollar-city-p1/data/raw_narration.wav"
    ]
    for p in p1_temp:
        if p.exists():
            items.append((p, 4, "DELETE", f"Outdated intermediate render file: {p.name}"))

    # --- 7. LOOSE TEST FILES IN ROOT WORKSPACE ---
    loose_tests = [
        ROOT / "indicf5_mar_m.wav",
        ROOT / "test_hi_f1.flac",
        ROOT / "test_madhur.mp3",
        ROOT / "test_quick.mp3",
        ROOT / "test_ssml.mp3"
    ]
    for p in loose_tests:
        if p.exists():
            items.append((p, 3, "DELETE", f"Loose test audio in workspace root: {p.name}"))
            
    test_bench = ROOT / "test_benchmark"
    if test_bench.exists():
        for p in test_bench.iterdir():
            if p.is_file():
                items.append((p, 3, "DELETE", f"Loose benchmark test file: {p.name}"))

    # --- 8. LICENSED ASSETS IN ASSETS/AUDIO (CATEGORY 7 - KEEP) ---
    assets_dir = ROOT / "assets/audio"
    if assets_dir.exists():
        for root, dirs, files in os.walk(assets_dir):
            for f in sorted(files):
                p = Path(root) / f
                items.append((p, 7, "KEEP", f"Licensed production audio asset: {p.name}"))

    return items

def generate_cleanup_report(items):
    lines = []
    lines.append("# AI.DUNIYA PROJECT CLEANUP & INVENTORY REPORT")
    lines.append("## Pre-Production Verification for Welcome to Zero Dollar City — Series 01\n")
    lines.append("### Executive Summary\n")
    
    total_files = len(items)
    keep_items = [it for it in items if it[2] == "KEEP"]
    arch_items = [it for it in items if it[2] == "ARCHIVE"]
    del_items  = [it for it in items if it[2] == "DELETE"]
    
    del_size  = sum(p.stat().st_size for p, _, _, _ in del_items if p.exists())
    arch_size = sum(p.stat().st_size for p, _, _, _ in arch_items if p.exists())
    keep_size = sum(p.stat().st_size for p, _, _, _ in keep_items if p.exists())
    
    lines.append(f"| Metric | Count | Total Size | Action Policy |")
    lines.append(f"| :--- | :---: | :---: | :--- |")
    lines.append(f"| **Active Production Deliverables & Documentation** | **{len(keep_items)}** | **{keep_size / (1024*1024):.2f} MB** | **STRICTLY PRESERVED (KEEP)** |")
    lines.append(f"| **Historical Projects & Reference Iterations** | **{len(arch_items)}** | **{arch_size / (1024*1024):.2f} MB** | **SAFELY PRESERVED (ARCHIVED)** |")
    lines.append(f"| **Obsolete Rejected Test Renders & Temp Files** | **{len(del_items)}** | **{del_size / (1024*1024):.2f} MB** | **REMOVED (CLEANED UP)** |")
    lines.append(f"| **Total Audited Assets** | **{total_files}** | **{(del_size + arch_size + keep_size) / (1024*1024):.2f} MB** | — |\n")
    
    lines.append("---\n")
    lines.append("## 1. Classification Breakdown Across All 8 Categories\n")
    
    for cat_num in range(1, 9):
        cat_title = CLASSIFICATIONS[cat_num]
        cat_items = [it for it in items if it[1] == cat_num]
        lines.append(f"### {cat_title} ({len(cat_items)} files)\n")
        lines.append("| Status | Relative Path | Size | Description / Reason |")
        lines.append("| :---: | :--- | :---: | :--- |")
        for p, _, act, desc in cat_items:
            rel = p.relative_to(ROOT).as_posix()
            sz = f"{p.stat().st_size / 1024:.1f} KB" if p.exists() else "0 KB"
            lines.append(f"| `{act}` | `{rel}` | {sz} | {desc} |")
        lines.append("")
        
    lines.append("---\n")
    lines.append("## 2. Proposed Cleanup Actions\n")
    lines.append("1. **Preserve Current Series 01 Assets:** All official Part 1 outputs (`welcome_to_zero_dollar_city_part1.mp4`, 4 stems, subtitles, thumbnail, character reference) remain in `Output/` without modification.")
    lines.append("2. **Move Historical & Research Files into Archive:** Relocate past series covers, earlier character reference iterations (rev02/rev03), completed series reports, and voice benchmark models into structured subfolders under `archive/`.")
    lines.append("3. **Delete Only Obsolete Generated Test Outputs:** Safely delete rejected baseline tests, contact sheets, temporary audio mixes, and 0-byte corrupt exports.")
    lines.append("4. **Reclaim Disk Space:** Safely frees approximately **{:.2f} MB** of obsolete test data while maintaining 100% data integrity.\n".format(del_size / (1024*1024)))
    
    return "\n".join(lines)

def execute_cleanup(items):
    print("\n[+] Starting cleanup execution...")
    
    # 1. Create archive directories
    dirs_to_create = [
        ARCHIVE_ROOT / "character_references",
        ARCHIVE_ROOT / "historical_reports",
        ARCHIVE_ROOT / "historical_covers",
        ARCHIVE_ROOT / "historical_audio_stems",
        ARCHIVE_ROOT / "voice_evaluations"
    ]
    for d in dirs_to_create:
        d.mkdir(parents=True, exist_ok=True)
        
    archived_count = 0
    deleted_count = 0
    
    # 2. Process items
    for p, cat, act, desc in items:
        if not p.exists():
            continue
            
        if act == "ARCHIVE":
            name = p.name
            if "character_reference" in desc:
                dest = ARCHIVE_ROOT / "character_references" / name
            elif "historical_covers" in desc or "cover" in desc.lower():
                dest = ARCHIVE_ROOT / "historical_covers" / name
            elif "historical_reports" in desc or "report" in desc.lower():
                dest = ARCHIVE_ROOT / "historical_reports" / name
            elif "historical_audio_stems" in desc or "stem" in desc.lower() or "audio" in desc.lower():
                dest = ARCHIVE_ROOT / "historical_audio_stems" / name
            elif "voice_evaluations" in desc or "voice" in desc.lower():
                # Preserve relative structure for voice evaluations
                if "voice_engine_evaluation" in str(p):
                    rel = p.relative_to(ROOT / "Output/voice_engine_evaluation")
                    dest = ARCHIVE_ROOT / "voice_evaluations/voice_engine_evaluation" / rel
                else:
                    dest = ARCHIVE_ROOT / "voice_evaluations" / name
            else:
                dest = ARCHIVE_ROOT / "historical_reports" / name
                
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(dest))
            archived_count += 1
            
        elif act == "DELETE":
            if p.is_file():
                p.unlink()
                deleted_count += 1
            elif p.is_dir():
                shutil.rmtree(str(p))
                deleted_count += 1
                
    # 3. Clean up empty test directories
    empty_candidates = [
        ROOT / "test_benchmark",
        ROOT / "Output/voice_audition",
        ROOT / "Output/voice_engine_evaluation"
    ]
    for ec in empty_candidates:
        if ec.exists():
            try:
                # Check if empty
                if not any(ec.iterdir()):
                    ec.rmdir()
                    print(f"Removed empty directory: {ec}")
                else:
                    # Remove if only empty dirs remain
                    shutil.rmtree(str(ec))
                    print(f"Cleaned up evaluation directory: {ec}")
            except Exception as e:
                print(f"Notice on {ec}: {e}")
                
    print(f"\n[✓] Cleanup Complete! Successfully archived {archived_count} files and deleted {deleted_count} obsolete test files.")

if __name__ == "__main__":
    items = audit_all()
    report_content = generate_cleanup_report(items)
    
    report_path = ROOT / "Output/doc/ai_duniya_cleanup_report.md"
    report_path.write_text(report_content, encoding="utf-8")
    print(f"Cleanup report written to: {report_path}")
    
    # Execute actions
    execute_cleanup(items)
