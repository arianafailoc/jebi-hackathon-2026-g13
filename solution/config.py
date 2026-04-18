"""
Configuration file for Mining Productivity 2.0

Edit this file to tune parameters without touching the main code.
All parameters are documented below.
"""

# ============================================================================
# VIDEO PROCESSING PARAMETERS
# ============================================================================

VIDEO = {
    # Resize scale: how much to shrink video for speed
    # 0.3 = 30% of original (fast, good detail)
    # 0.2 = 20% of original (very fast, less detail)
    # 0.5 = 50% of original (slower, more detail)
    'resize_scale': 0.3,
    
    # Frame skip: process every N-th frame
    # 1 = process every frame (slow, accurate)
    # 2 = process every 2nd frame (faster)
    # 3 = process every 3rd frame (much faster)
    'frame_skip': 1,
    
    # Threshold for pixel change detection
    # Lower = more sensitive (more noise)
    # Higher = less sensitive (misses subtle movement)
    'motion_threshold': 10,
    
    # Smoothing window: frames to average for noise reduction
    # Higher = more smoothing (loses detail)
    # Lower = less smoothing (noisier)
    'smooth_window_size': 15,
}

# ============================================================================
# CYCLE DETECTION PARAMETERS
# ============================================================================

CYCLE_DETECTION = {
    # Percentile threshold for peak detection
    # 60 = very permissive (detects more peaks, more false positives)
    # 70 = balanced (default, recommended)
    # 80 = very selective (detects fewer peaks, misses some cycles)
    'height_percentile': 70,
    
    # Minimum distance between peaks (in fps units)
    # Lower = more peaks
    # Higher = fewer peaks
    # Default = 2*fps (about 2 seconds at 60 fps)
    'min_peak_distance_factor': 2.0,
    
    # Maximum time gap to group peaks as one event (seconds)
    # Lower = more events grouped
    # Higher = fewer events grouped
    'peak_separation_seconds': 3,
    
    # Cycle duration constraints (seconds)
    # Minimum expected cycle duration
    'min_cycle_duration_seconds': 20,
    
    # Maximum expected cycle duration
    'max_cycle_duration_seconds': 120,
}

# ============================================================================
# PRODUCTIVITY CALCULATION PARAMETERS
# ============================================================================

PRODUCTIVITY = {
    # Assumed load per cycle (tons)
    # Change based on actual bucket capacity
    # Hitachi EX-5600 typical: 30-50 tons
    'tons_per_cycle': 50,
    
    # Signal threshold for uptime calculation
    # Used to determine if equipment is active
    'uptime_signal_threshold': 0.001,
}

# ============================================================================
# BOTTLENECK DETECTION PARAMETERS
# ============================================================================

BOTTLENECKS = {
    # Coefficient of variation threshold for "high variability"
    # > 0.25 = 25% variation (high = problematic)
    'high_variability_threshold': 0.25,
    
    # Percentile for "slow cycles"
    # Cycles slower than mean + N*std
    'slow_cycle_std_multiplier': 1.0,
    
    # Percentage of cycles that should be slow to flag as issue
    'slow_cycle_percentage_threshold': 0.20,
    
    # Downtime percentage to flag as problematic
    'high_downtime_threshold_percent': 20,
}

# ============================================================================
# OUTPUT PARAMETERS
# ============================================================================

OUTPUT = {
    # Output directory for results
    'output_dir': './outputs',
    
    # Whether to save raw signal data
    'save_raw_signal': True,
    
    # Whether to save detailed cycle data
    'save_detailed_cycles': True,
    
    # Whether to generate HTML report
    'generate_html_report': True,
}

# ============================================================================
# QUICK PRESETS
# ============================================================================

PRESETS = {
    # Preset 1: Default (balanced)
    'balanced': {
        'height_percentile': 70,
        'peak_separation_seconds': 3,
        'resize_scale': 0.3,
        'description': 'Balanced detection - good for most cases'
    },
    
    # Preset 2: Aggressive (detects more)
    'aggressive': {
        'height_percentile': 60,
        'peak_separation_seconds': 2,
        'resize_scale': 0.3,
        'description': 'More permissive - catches smaller cycles'
    },
    
    # Preset 3: Conservative (detects less, fewer false positives)
    'conservative': {
        'height_percentile': 80,
        'peak_separation_seconds': 5,
        'resize_scale': 0.3,
        'description': 'More selective - fewer false positives'
    },
    
    # Preset 4: Fast (for quick testing)
    'fast': {
        'height_percentile': 70,
        'peak_separation_seconds': 3,
        'resize_scale': 0.2,
        'frame_skip': 2,
        'description': 'Fast processing - trades some accuracy for speed'
    },
    
    # Preset 5: Detailed (for high quality)
    'detailed': {
        'height_percentile': 70,
        'peak_separation_seconds': 3,
        'resize_scale': 0.5,
        'frame_skip': 1,
        'smooth_window_size': 25,
        'description': 'High detail - slower but more accurate'
    },
}

# ============================================================================
# HOW TO USE THIS FILE
# ============================================================================

"""
1. To change a parameter, edit the value above
   
   Example: To be more selective in peak detection:
   'height_percentile': 70  →  'height_percentile': 80

2. To use a preset, pass it to main.py:
   
   In solution/main.py, at the top:
   from config import PRESETS
   config = PRESETS['aggressive']  # or 'conservative', 'fast', etc.

3. To apply custom config in main.py:
   
   from config import VIDEO, CYCLE_DETECTION
   
   # Then use these values in your functions
   video_result = process_video_file(
       str(video_left),
       resize_scale=VIDEO['resize_scale'],
       frame_skip=VIDEO['frame_skip']
   )

TROUBLESHOOTING:
- Too many false cycles? → Increase height_percentile (75-80)
- Missing some cycles? → Decrease height_percentile (60-65)
- Very slow? → Decrease resize_scale (0.2) or increase frame_skip (2)
- Lots of noise? → Increase smooth_window_size (20-30)
"""
