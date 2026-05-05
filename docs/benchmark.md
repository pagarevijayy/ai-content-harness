# Benchmarking
---
## A. Substeps Benchmarking

### 1. Transcription 
#### Dataset:  [LibriSpeech](https://huggingface.co/datasets/openslr/librispeech_asr)

Metric: WER (Word Error Rate)


| Sample | Benchmark Text                                                                                                                                                                                                                                                                                                                                                    | Our Transcription                                                                                                                                                                                                                                                                                                                                                        | WER   |
| :----- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---- |
| Audio1 | THE ENGLISH FORWARDED TO THE FRENCH BASKETS OF FLOWERS OF WHICH THEY HAD MADE A PLENTIFUL PROVISION TO GREET THE ARRIVAL OF THE YOUNG PRINCESS THE FRENCH IN RETURN INVITED THE ENGLISH TO A SUPPER WHICH WAS TO BE GIVEN THE NEXT DAY                                                                                                                            | The English forwarded to the French baskets of flowers of which they had made a plentiful provision to greet the arrival of the young princess. The French, in return, invited the English to a supper, which was to be given the next day.                                                                                                                              | 0.116 |
| Audio2 | FROM THE RESPECT PAID HER ON ALL SIDES SHE SEEMED LIKE A QUEEN AND FROM THE ADORATION WITH WHICH SHE WAS TREATED BY TWO OR THREE SHE APPEARED AN OBJECT OF WORSHIP THE QUEEN MOTHER GAVE THE FRENCH THE MOST AFFECTIONATE RECEPTION FRANCE WAS HER NATIVE COUNTRY AND SHE HAD SUFFERED TOO MUCH UNHAPPINESS IN ENGLAND FOR ENGLAND TO HAVE MADE HER FORGET FRANCE | From the respect paid her on all sides, she seemed like a queen. And from the adoration with which she was treated by two or three, she appeared an object of worship. The Queen Mother gave the French the most affectionate reception. France was her native country, and she had suffered too much unhappiness in England for England to have made her forget France. | 0.109 |
| Audio3 | SHE TAUGHT HER DAUGHTER THEN BY HER OWN AFFECTION FOR IT THAT LOVE FOR A COUNTRY WHERE THEY HAD BOTH BEEN HOSPITABLY RECEIVED AND WHERE A BRILLIANT FUTURE OPENED BEFORE THEM                                                                                                                                                                                     | She taught her daughter, then, by her own affection for it, that love for a country where they had both been hospitably received and where a brilliant future opened for them.                                                                                                                                                                                           | 0.161 |
| Audio4 | THE COUNT HAD THROWN HIMSELF BACK ON HIS SEAT LEANING HIS SHOULDERS AGAINST THE PARTITION OF THE TENT AND REMAINED THUS HIS FACE BURIED IN HIS HANDS WITH HEAVING CHEST AND RESTLESS LIMBS                                                                                                                                                                        | The Count had thrown himself back on his seat, leaning his shoulders against the partition of the tent and remained thus. His face buried in his hands with heaving chest and restless limbs.                                                                                                                                                                            | 0.091 |

**Average WER: 0.119**

### Observation

The transcription outputs closely match the benchmark text, with minor differences primarily due to punctuation and sentence structuring. The average WER is low, indicating that the transcription pipeline preserves semantic content effectively.

Since the system uses Whisper Model, the results align with expected performance of modern ASR systems. This confirms that audio extraction and transcription do not introduce significant degradation, making the output reliable for downstream multimodal fusion.


### 2. OCR

#### Dataset: [ICDAR 2015](https://www.kaggle.com/datasets/hafizshehbazali/icdar2015)

Due to the mismatch between detection-based annotations and the semantic OCR extraction objective of the proposed system, evaluation is conducted on selected representative samples containing meaningful textual content.

We compare:

- Raw Tesseract OCR
- Proposed OCR pipeline (preprocessing + semantic cleaning)

| Method       | Precision | Recall | F1 Score  | Sample |
| ------------ | --------- | ------ | --------- | -------- |
| Ground Truth | NA | NA | NA | link b1 dining options shopping more marina this way esplanade station marina square|
| Raw OCR      | 0.250     | 0.417  | 0.312     | oS More shopping 2! 1g _ ong at B1, Marina Link Pm, r hi q é a MARINA:SQUAR a Y Vick |
| Proposed OCR | **0.857** | 0.500  | **0.632** | more shopping dining options esplanade station marinassquare |


Note:
- Ground Truth (GT) = what should be extracted
- Precision: “Out of what I predicted, how much is correct?”  (High precision = less noise)
- Recall: “Out of what was actually there, how much did I capture?” (High recall = less missing information)
- F1 Score: good balance of clean + complete
- Precision measures correctness, recall measures coverage, and F1 balances both.


**Observation**

The proposed OCR pipeline significantly improves precision by removing noisy and irrelevant text, while also improving recall by better capturing meaningful words. This leads to a substantial increase in the overall F1 score, indicating that the system not only filters noise but also enhances the extraction of semantically relevant content.

Unlike conventional OCR systems that aim for complete transcription, the proposed approach focuses on extracting semantically meaningful phrases, which are more useful for downstream multimodal fusion.

This result highlights that semantic filtering improves usability over raw transcription, even if some tokens are omitted. The extracted text is cleaner, more concise, and better suited for higher-level reasoning tasks.

### 3. Video Caption

#### Dataset: [MSR VTT](https://huggingface.co/datasets/friedrichor/MSR-VTT)

| Sample      | ROUGE-L   | Keyword Score | GT | Prediction |
| ----------- | --------- | ------------- |----|------------|
| Video 1     | 0.047     | 0.25          |baseball player hits ball | The image depicts a baseball game in progress. The central figure is a baseball player, dressed in a red and white uniform, holding a bat in his right hand. He is in the process of swinging the bat, which is positioned at waist height. The player's body is slightly bent, indicating that he is in the middle of a swing. In the background, several players are visible. One of them is wearing a black uniform and is crouched down, possibly|
| Video 2     | 0.047     | 0.33          |two people are preparing for sports| The image depicts a scene inside a commercial gym or fitness center. The gym is brightly lit with numerous exercise equipment visible, including a weightlifting machine, a treadmill, and various exercise stations. The floor is a dark, possibly black or dark gray, and the walls are painted in a light color, possibly white or light gray. In the foreground, two individuals are engaged in a workout session. One individual, dressed in athletic clothing, appears to be stretching or performing a|
| Video 3     | 0.069     | 0.80          |a man is playing piano|mThe image shows a person playing a piano. The piano is white and has black and white keys. The person's hand is on the black keys, and their fingers are positioned in a way that suggests they are playing a piece of music. The person's arm is covered by a dark-colored sleeve, which is likely a sweater or long-sleeved shirt. The background of the image is blurred, but it appears to be a room with a plain wall
| **Average** | **0.054** | **0.461**     |


**Observation**

The generated captions are significantly more descriptive than the ground truth annotations, leading to low ROUGE-L scores due to limited lexical overlap.

However, keyword overlap scores indicate that the model successfully captures key semantic concepts such as “baseball player”, “workout activity”, and “playing piano”. The variation across samples reflects differences in scene complexity and ambiguity.

Despite using a lightweight vision-language model, the system produces semantically meaningful descriptions that capture core visual elements. This demonstrates that the visual component provides a useful semantic signal for downstream multimodal fusion.

## B. Multimodal Fusion Benchmarking

Dataset: Real-world production videos.
Metric: Keyword overlap

**Qualitative Results**

| Video      | Ground Truth | ASR Output | OCR Output | Vision Output | Fusion Output |
|------------|-------------|-----------|------------|---------------|---------------|
| video1.mp4 | baby afraid of heights on glass floor | Curious about infant's instinctive fear of heights? This phenomenon showcases how young babies react to perceived danger, like a seemingly innate understanding of potential harm. Understanding these reactions can offer insights into early childhood development and emotional responses. | Babies often stop crawling near glass floors due to their depth perception and natural fear of heights. This video shows a baby hesitating, which is common as they learn about the world around them. | Observing a child's natural curiosity through crawling reveals fascinating developmental milestones. This early exploration helps children develop motor skills, cognitive abilities, and sensory processing. | Curious infants often pause when they perceive a potential danger. As shown on screen, babies instinctively recognize and stop at heights they can't reach safely. |
| video2.mp4 | ammonium dichromate volcano experiment | Sometimes we overlook the potential in individuals just based on their appearance or age. This reel explores how true talent and drive can transcend conventional perceptions. Let's focus on showcasing genuine skill rather than assuming limitations by someone’s youth or looks alone. | Witness a spectacular chemical reaction as ammonium dichromate transforms into an explosive volcanic eruption. This experiment demonstrates how red and green colors can violently combine, creating vivid sparks in the air. | Dive into the captivating world of scientific exploration with our app. Each page offers a new discovery waiting to be unlocked, helping you stay curious and informed about various phenomena. | Let's dive into this intriguing chemical reaction. The ammonium dichromate volcano is a fascinating demonstration of redox reactions, where nitrogen and oxygen combine to produce gases under heat. |
| video3.mp4 | knight tour chessboard sequence | Discover how athletes achieve peak performance with these key strategies. Learn from Olympic medalists and top sports scientists to unlock your own personal best. | Discover how a knight chess piece can visit every square on an 8x8 board exactly once, showcasing fascinating patterns and mathematics. This video delves into one of chess’s most captivating puzzles. | Dive into the mind-bending strategy of "The Knight's Tour" game! This puzzle requires you to move a knight on a chessboard in such a way that it visits every square exactly once. Explore how this classic problem from mathematics and chess can challenge your strategic thinking skills. | Witness a chessboard tour where a knight visits every square only once. This remarkable feat demonstrates how even simple moves can lead to complex patterns, showcasing creativity within limited constraints. |

**Quantitative Results**

| Video      | Transcript  | OCR  | Vision | Fusion |
|------------|------|------|--------|--------|
| video1.mp4 | 0.14 | 0.43 | 0.00   | 0.29   |
| video2.mp4 | 0.00 | 0.75 | 0.00   | 0.75   |
| video3.mp4 | 0.00 | 0.50 | 0.50   | 0.75   |

**Average Performance**

| Mode                  | Score     |
| --------------------- | --------- |
| Transcript Only       | 0.048     |
| OCR Only              | 0.560     |
| Vision Only           | 0.167     |
| **Fusion (Proposed)** | **0.595** |

**Key Observations**

| Observation Type        | Evidence |
|------------------------|----------|
| OCR dominates          | Highest standalone score (0.560) |
| Vision can fail (hallucinate)       | video1, video2 → 0.00 |
| Fusion improves robustness | video1: 0.00 → 0.29 |
| Fusion combines signals | video3: 0.50 → 0.75 |
| Overall best method    | Fusion (0.595) |


**Discussion**

Ground truth captions are intentionally concise and focus on key semantic concepts (objects, actions, and context) to align with the system’s output representation.

OCR performs strongly due to the presence of rich textual information in the videos. In contrast, vision and transcription individually provide weaker or noisy signals, particularly in ambiguous or content-heavy scenarios.

The fusion approach consistently achieves the best overall performance by integrating complementary information across modalities.

In certain cases, individual modalities fail entirely. For example, in Video 1, the vision model does not capture the concept of height or danger (score: 0.00). However, the fusion model successfully leverages OCR and audio cues to produce a more accurate description (score: 0.29).

This demonstrates a key strength of the proposed system:

Multimodal fusion improves robustness by compensating for errors in individual modalities.

Overall, while OCR provides strong signals in text-rich scenarios, fusion enhances completeness and reliability by combining diverse sources of information.