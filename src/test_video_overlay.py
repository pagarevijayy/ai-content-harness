import os
import logging
import warnings

# 🔕 Disable all warnings
warnings.filterwarnings("ignore")

# 🔕 Disable transformers + HF logs
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)

# 🔕 Disable tqdm progress bars
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"

# 🔕 Disable HF telemetry warning
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

# from modules.video_overlay import create_reel

video = "video1.mp4"

# content = generate_content(ocr_text, transcript_text, vision_caption)

content = {"top_3": [{"style": "viral", "hook": "Discover babies' earliest glimpses of fear.", "caption": "Dive into the mysterious world where science meets infancy as we uncover why some tots hesitate before taking their first steps on glass floors, peering curiously at objects below but with a natural trepidation towards heights - an astonishing display of instinctual depth perception and cautious behavior.", "hashtags": "#BabyBehavior #EarlyDevelopment #GlassFloorTest #DepthPerception #ChildhoodScience", "score": 10}, {"style": "educational", "hook": "discovering early fears", "caption": "Scientists have delved into the curious habits of babies, uncovering fascinating insights about our earliest depth perception and natural caution towards heights. As infants navigate their world on a transparent surface like glass flooring, they instinctively show signs that this fear is hardwired even before birth—a revelation from École Supérieure de Paris (ESSP).", "hashtags": "baby science babies depth perception nature learn #BabyScience101 #InfantExploration #NatureInsight #DepthPerceptionDiscovery #FearOfHeightsUnveiled", "score": 10}, {"style": "storytelling", "hook": "baby confronts fear of heights on glass floor", "caption": "Today's adventure took an unexpected turn when our little explorer, no more than two years old, faced his biggest challenge yet. With each tentative step onto the seemingly endless expanse of mirrored clarity beneath him, he was not just testing his balance but also confronting a primal fear that lies dormant within us all - acrophobia. His eyes sparkled with uncertainty and wonder as they met mine; our silent exchange spoke volumes about this milestone in sensory development, where the invisible threads of depth perception become tangible for those brave enough to explore them.", "hashtags": "#ChildhoodDiscovery #BabySteps #DepthPerceptionDive #NaturalFearOfHeights #GlassRoofExperiment", "score": 10}], "best": {"style": "viral", "hook": "Fear of heights is a natural instinct!! 😳", "caption": "Dive into the mysterious world where science meets infancy as we uncover why some tots hesitate before taking their first steps on glass floors, peering curiously at objects below but with a natural trepidation towards heights - an astonishing display of instinctual depth perception and cautious behavior.", "hashtags": "#BabyBehavior #EarlyDevelopment #GlassFloorTest #DepthPerception #ChildhoodScience", "score": 10}}

# print('\n' + content["best"]["hook"] + '\n' + content["best"]["caption"] + '\n' + content["best"]["hashtags"])

hook = content["best"]["hook"]

# create_reel(
#     input_video=f"../output/{video}_cropped.mp4",
#     output_video=f"../output/{video}_final.mp4",
#     hook=hook,
#     page_handle="@technologypro.in",
# )   

# print("✅ Reel generated successfully")

from modules.video_edits_overlay import ReelGenerator

FONT = "../assets/fonts/Poppins/Poppins-Bold.ttf"

# Usage
# Change use_blur=False if you want to go back to black bars
generator = ReelGenerator(font_path=FONT, use_blur=True)

generator.create_reel(
    f"../output/{video}_cropped.mp4", 
    f"../output/{video}_final.mp4", 
    hook,
    "@technologypro.in",
    logo_path="../assets/logos/techpro.png"
)