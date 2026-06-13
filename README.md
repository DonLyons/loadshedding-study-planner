# Loadshedding Study Planner
> A python CLI Tool that fetches your area's loadshedding schedule via the [EskomSePush API](https://eskomsepush.gumroad.com/l/api) and calculates the best available study sessions around power outages and your preferred study times.

## Features
- Fetches live loadshedding schedules by suburb/area
- Supports reading proposed stage schedules (1-8) or live stage detection
- Calculates uninterrupted study windows around the loadshedding outages
- Fetches, calculates and displays your API request allowance so you don't unknowingly use up your quota
- Incorporates a `--test` flag for free simulated API responses used during development
- Colour formatted terminal output for easy reading

## The Problem it Solves
South Africa's rolling blackouts (loadshedding) make consistent study scheduling and planning difficult. Outages shift, often daily, across stages and areas, and manually cross-referencing a schedule to find free windows for studying without interruption is tedious, especially over multiple days affecting study routine and consistency.

This tool automates that: give it your area, tell it to get Live results (or the stage you are preparing for in the case of a change), and the hours you want to study, 
and it hands back only the sessions where the power will actually be on. Built during a 
period of active loadshedding, it's built to be useful whenever loadshedding returns.


## Requirements
- Python 3.7+
- [EskomSePush API](https://eskomsepush.gumroad.com/l/api) key

## Getting started
### 1. Clone the repo and install dependencies
```bash
git clone https://github.com/DonLyons/loadshedding-study-planner.git
cd loadshedding-study-planner
pip install -r requirements.txt
```
### 2. Add your API key
Create a ```.env``` file in the project root:
```
API_KEY=your_esp_api_key
```

## Usage
**Normal**
```bash
python loadshedding_study_planner.py
```

**Test Mode (simulated API data, free on quota)**
```bash
python loadshedding_study_planner.py --test
```

### Guide
**You will be prompted for:**


| Prompt | Example Input |
|---|---|
| Area/Suburb Name | `Bellville` |
| Loadshedding Stage | `5` or `Live` |
| Study Start Time | `08:00` |
| Study End Time | `18:25` |


### Output:
Day-by-day breakdown of your loadshedding slots and the study sessions that fit around them and your start/end times. It starts from the current day and spans 7 days.

### Example Output

```
 ===================================================
              LOADSHEDDING STUDY PLANNER             
  Area: Bellville
  Stage 5
  Target Study Timeframe: 08:00 - 18:25
  ===================================================

  Monday                                   2026-06-15
  Loadshedding: 02:00-04:30, 10:00-12:30, 16:00-20:30

  Study Sessions
  Session 1: 08:00 - 10:00
  Session 2: 12:30 - 16:00

  ===================================================

  Tuesday                                  2026-06-16
  Loadshedding: 02:00-04:30, 10:00-12:30, 18:00-20:30

  Study Sessions
  Session 1: 08:00 - 10:00
  Session 2: 12:30 - 18:00

  ===================================================

  Wednesday                                2026-06-17
  Loadshedding: 00:00-02:30, 08:00-10:30, 16:00-18:30

  Study Sessions
  Session 1: 10:30 - 16:00

  ===================================================

  Thursday                                 2026-06-18
  Loadshedding: 00:00-02:30, 06:00-10:30, 16:00-18:30

  Study Sessions
  Session 1: 10:30 - 16:00

  ===================================================

  Friday                                   2026-06-19
  Loadshedding: 00:00-02:30, 08:00-10:30, 14:00-18:30

  Study Sessions
  Session 1: 10:30 - 14:00

  ===================================================
  
  Saturday                                 2026-06-20
  Loadshedding: 00:00-04:30, 10:00-12:30, 18:00-20:30

  Study Sessions
  Session 1: 08:00 - 10:00
  Session 2: 12:30 - 18:00

  ===================================================

  Sunday                                   2026-06-21
  Loadshedding: 02:00-04:30, 08:00-12:30, 18:00-20:30

  Study Sessions
  Session 1: 12:30 - 18:00

  ===================================================
  ```

  ## Project Structure
  ```
  loadshedding-study-planner/
  ├── loadshedding_study_planner.py        # Main app
  ├── .env                                 # API Key (File not committed)
  ├── .gitignore
  └── README.md
  ```

  ## Limitations and Future Improvements
  - Electricity is provided through 2 domains being Cape Town Municipality and National which often have different loadshedding stages. In the application, the default is set to Cape Town Municipality's Loadshedding status from the EskomSePush API. If you are in another region, you may want to adjust this in `get_info()` until this limitation is resolved.
  - Area search returns the first result (This is accurate on most use cases but for ambiguous area names, try be more specific)

  ## License
  MIT
