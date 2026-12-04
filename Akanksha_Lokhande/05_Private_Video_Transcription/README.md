\# Private YouTube Video Transcription Testing



\*\*Submitted By:\*\* Akanksha Lokhande  

\*\*Role:\*\* AI/ML Intern  

\*\*Organization:\*\* NubeEra Technologies Pvt. Ltd.  

\*\*Date:\*\* 4 December 2026



\## 1. Project Objective



To test private YouTube video transcription and develop a secure direct audio transcription pipeline using Faster Whisper, GitHub Actions, and Kaggle.



\## 2. Tasks Completed



\- Private YouTube video authentication using an authorized account.

\- Private video audio downloading using yt-dlp.

\- Local transcription using OpenAI Whisper and Faster Whisper.

\- Direct audio input support in the existing transcription pipeline.

\- Audio format, duration, and input validation.

\- Safe audio file cleanup protection.

\- Public YouTube URL regression testing.

\- Automated unit testing and GitHub Actions CI integration.

\- Private Kaggle dataset creation using synthetic audio.

\- Successful cloud transcription using Faster Whisper.

\- Cloud output generation and verification.



\## 3. Technologies Used



\- Python

\- yt-dlp

\- OpenAI Whisper

\- Faster Whisper

\- FFmpeg and FFprobe

\- Git and GitHub

\- GitHub Actions

\- Kaggle API

\- Deno



\## 4. Testing Results



| Test | Result |

|---|---|

| Private video authentication | Passed |

| Private video audio download | Passed |

| Local Whisper transcription | Passed |

| Faster Whisper transcription | Passed |

| Direct audio integration | Passed |

| Public URL regression | Passed |

| Automated unit tests | 9 tests passed in earlier CI testing |

| GitHub Actions CI | Passed |

| Synthetic audio cloud transcription | Passed |

| Kaggle Notebook Version #3 | Successful |

| Cloud output download | Passed |

| GPU Notebook Version #2 | Failed |



\## 5. Cloud Execution Summary



\- Total inputs: 1

\- Successful: 1

\- Failed: 0

\- Detected language: English

\- Execution status: Complete

\- Generated formats: TXT, SRT, VTT and JSON



\## 6. Security Measures



\- Private audio files excluded from Git tracking.

\- No YouTube session cookies transferred during direct audio cloud testing.

\- Separate private Kaggle dataset created.

\- Synthetic audio used for cloud testing.

\- Source audio protected from automatic cleanup.

\- Credentials and actual private transcripts excluded from submission.



\## 7. Repository and Resource Links



\*\*GitHub Repository:\*\*  

https://github.com/lakanksha452-svg/project2



\*\*Development Branch:\*\*  

feature/secure-private-transcription



\*\*Pull Request:\*\*  

https://github.com/lakanksha452-svg/project2/pull/1



\*\*Kaggle Dataset (Private):\*\*  

https://www.kaggle.com/datasets/akankshalokhande22/private-audio-transcription-requests



\*\*Kaggle Notebook:\*\*  

https://www.kaggle.com/code/akankshalokhande22/private-audio-transcriber



\## 8. Pending Verification and Limitations



\- Actual private YouTube video automated cloud transcription requires further security approval and testing.

\- GPU execution failure requires investigation.

\- Four-hour duration rejection test result requires confirmation.

\- Final notebook and dataset sharing permissions require verification.

\- Minor transcription spelling and formatting differences were observed.



\## 9. Conclusion



Private YouTube video transcription was successfully tested in the local environment. The secure direct audio pipeline was developed and successfully tested in the Kaggle cloud environment using synthetic audio. Automated validation and GitHub Actions CI checks were also completed successfully.



The current implementation demonstrates a method of cloud transcription without transferring YouTube session credentials.

