from datetime import datetime
from dotenv import load_dotenv
import os
import requests
import json
import sys

URL = "https://developer.sepush.co.za/business/3.0"
load_dotenv()
API_KEY=os.getenv("API_KEY")

if not API_KEY:
    print("  API key not found")
    sys.exit(1)

# Colours
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"

# Styles
BOLD = "\033[1m"
UNDERLINE = "\033[4m"
RESET = "\033[0m"

def main():
    # Determine API Quota to determine rates remaining and limits of users API Key
    get_allowance()
    
    user_info = get_info()

    # Dev tool: runs a simulation test
    test = False
    if len(sys.argv) > 1:
        if (sys.argv[1] == "--test"):
            test = True

    # Message for user during api call delays
    print("\n  Getting Stage Information...")
    print("\n  Calculating Study Sessiosn...")

    if not user_info["stage"] == 0:
        # Return loadshedding schedule in json format
        schedule = get_schedule(user_info["area_id"], user_info["stage"], test = test)
        
        # Calculate study sessions between loadshedding slots
        sessions = get_sessions(schedule, user_info["start"], user_info["end"])
        
        output_data(schedule, sessions, user_info["area"], f"Stage {user_info['stage']}", user_info["start"], user_info["end"])
        
    else:
        # Return users full session and inform them of no loadshedding
        sessions = get_sessions([], user_info["start"], user_info["end"])
        output_data([], sessions, user_info["area"], "Stage 0", user_info["start"], user_info["end"])



# Extract necessary info from user
def get_info():
    area = input("  Enter your area/suburb name: ").lower().strip()
    while True:
        stage = input("\n  Enter desired load shedding stage for schedule (1-8, or 'Live' to fetch live data): ").strip()
        if stage in ["live", "Live"]:
         # Determine if stage is live, then determine current stage, otherwise use defined stage
            headers = {"token": API_KEY}
            # Handle API request exception
            try:
                status_response = requests.get(f"{URL}/status", headers=headers)
                status_response.raise_for_status()
            except requests.RequestException:
                print("  Unable to contact ESP API.")
                return
            data_status = status_response.json()

            # Extract current stage (Here the stage for power supplied by cape town municipality is extracted instead of national power supplied. See README for further information.)
            stage = data_status["status"]["capetown"]["stage"]
            break
        else:
            # Ensure stage input is valid
            try:
                if int(stage) in range(1, 9):
                    # Proceed on valid input
                    break
                else:
                    print("  Invalid Stage, Please Try again. (Hint: 1-8 or Live)")
                    continue
            except ValueError:
                print("  Invalid Input, Please Try Again. (Hint: 1-8 or Live)")
            
    # API Area Identifier ID
    area_id = get_area_id(area)

    # Users preferred start and end times
    start_time = get_start_time()
    end_time = get_end_time()

    return {"area" : area,
            "area_id" : area_id,
            "stage" : int(stage),
            "start" : start_time,
            "end" : end_time}

def get_start_time():
    while True:
        start = input("\n  I want to start studying from (HH:MM): ")
        try:
            # Convert to a time obj
            start_time = datetime.strptime(start, "%H:%M").time()
        except ValueError:
            print("  Invalid time format. (Correct example: 08:00)")
            continue
        else:
            break
    return start_time

def get_end_time():
    while True:
        end = input("\n  I want to finish studying by (HH:MM): ")
        try:
            # Convert to a time obj
            end_time = datetime.strptime(end, "%H:%M").time()
        except ValueError:
            print("  Invalid time format. (Correct example: 18:00)")
            continue
        else:
            break
    return end_time

# Call ESP API to get the id of users area for future api calls
def get_area_id(area_name):
    headers = {"token": API_KEY}
    parameters = {"text" : area_name}
    try:
        response = requests.get(f"{URL}/areas_search", params=parameters, headers=headers)
        response.raise_for_status()
    except requests.RequestException:
        print("  Unable to contact ESP API.")
        return
    data = response.json()
    if not data['areas']:
        raise ValueError("Area not found")
    
    return data["areas"][0]["id"]




# Request ESP API and extract desired stage schedule
def get_schedule(area_id, stage_input, test=False):
    # Get Schedule ID of area for api calls
    schedule_id = get_schedule_id(area_id)

    # Dev test tool.
    # If "test" is in command line arguments, it includes test: current in api request
    # This returns sample data and is free on request quota
    if test:
        parameters = {"id" : schedule_id, "test" : "current"}
    else:
        parameters = {"id" : schedule_id}

    headers = {"token": API_KEY}
    try:
        response = requests.get(f"{URL}/schedule", params = parameters, headers=headers)
        response.raise_for_status()
    except requests.RequestException:
        print("  Unable to contact ESP API.")
        return
    data = response.json()

    # Filter through json and extract only needed information
    filtered = []
    i = 0
    for day in data["schedule"]["days"]:
        filtered.append({})
        filtered[i]["date"] = day["date"]
        filtered[i]["day"] = day["name"]
        filtered[i]["slots"] = []
        for stage_num in day["schedule"]:
            if stage_num["name"] == f"Stage {stage_input}":
                filtered[i]["slots"] = stage_num["slots"]
        i += 1
    return filtered

# Extract users area id for api calls (Used to identify area in api request)
def get_schedule_id(area_id):
    try:
        response = requests.get(f"{URL}/area", params={"id" : area_id}, headers={"token" : API_KEY})
        response.raise_for_status()
    except requests.RequestException:
        print("  Unable to contact ESP API")
        return
    data = response.json()

    # Validate output
    if not data["schedules"]:
        raise ValueError("No Schedule Found")
    
    schedule_id = data["schedules"][0]["id"]
    return schedule_id

def get_sessions(schedule, start, end):
    if not schedule == []:
        # Create empty days list
        all_days = []
        # Loops through each date in the json schedule
        for day in schedule:
            # Reset the users start and end times for each day
            # Ensuring that their preferred times remain the goal unless disrupted by a loadshedding slot
            user_start = start 
            user_end = end

            # Adapt user start and end to loadshedding schedule
            for slot in day["slots"]:
                # Extract when loadshedding starts and ends
                slot_start = datetime.fromisoformat(slot["start"]).time()
                slot_end = datetime.fromisoformat(slot["end"]).time()

                # Adjust users start/end time if it falls during loadshedding
                if slot_start <= user_start <= slot_end:
                    user_start = slot_end
                if slot_start <= user_end <= slot_end:
                    user_end = slot_start

            # Build list of alternating session starts/ends, it gets read in alternating order making up the sessions
            # Starts with users start time
            day_slots = [user_start]
            for slot in day["slots"]:
                # Add start and end of loadshedding slots in order
                slot_start = datetime.fromisoformat(slot["start"]).time()
                slot_end = datetime.fromisoformat(slot["end"]).time()

                # Ensure that sessions are only created between the users start and end
                if user_start < slot_start < user_end:   
                    day_slots.append(slot_start)
                    day_slots.append(slot_end)
            
            # Add users end to the end of the sessions list
            day_slots.append(user_end)

            # Remove anything outside the window after creation
            day_slots = [t for t in day_slots if user_start <= t <= user_end]

            # Ensure there is an even count
            if len(day_slots) % 2 != 0:
                day_slots.pop()

            all_days.append(day_slots)

        return all_days
    else:
        # If there is no loadshedding, the session is from user_start to user_end
        return [start, end]

def output_data(schedule_list, sessions, area_name, stage, user_start, user_end):
    print(f"\n  {YELLOW}===================================================")
    print(f"              LOADSHEDDING STUDY PLANNER             {RESET}")
    print(f"  Area: {area_name.title()}")
    print(f"  {stage}")
    print(f"  Target Study Timeframe: {user_start.strftime('%H:%M')} - {user_end.strftime('%H:%M')}")
    print(f"  {YELLOW}==================================================={RESET}")
    print()
    #if theres loadshedding:
    if not schedule_list == []:
        # loop through loadshedding schedule
        for day in range(len(schedule_list)):
            print(f"  {CYAN}{UNDERLINE}{schedule_list[day]['day']}                                 {schedule_list[day]['date']}{RESET}")
 
            slots = []
            for period in schedule_list[day]["slots"]:
                start = datetime.fromisoformat(period["start"]).time()
                end = datetime.fromisoformat(period["end"]).time()

                slots.append(f"{start.strftime('%H:%M')}-{end.strftime('%H:%M')}")
            
            # Create Formatted String
            loadshedding_string = ", ".join(slots)

            #Ouput
            print(f"  Loadshedding: {loadshedding_string}")
            print(f"\n  {BLUE}Study Sessions{RESET}")

            # print study sessions per day in sessions
            session_num = 1
            for time in range(0, len(sessions[day]), 2):
                print(f"  Session {session_num}: {sessions[day][time].strftime('%H:%M')} - {sessions[day][time + 1].strftime('%H:%M')}")
                session_num += 1
            print(f"\n  {YELLOW}==================================================={RESET}\n")
            
    else:
        print("  There currently no forseen loadshedding.")
        print("  Follow this schedule in the meantime: \n")
        # print study sessions per day in sessions
        session_num = 1
        for time in range(0, len(sessions), 2):
            print(f"  Session {session_num}: {sessions[time].strftime('%H:%M')} - {sessions[time + 1].strftime('%H:%M')}")
            session_num += 1


# Determine API Quota to determine rates remaining and limits of users API Key
def get_allowance():
    try:
        response = requests.get(f"{URL}/api_allowance", headers={"token": API_KEY})
        response.raise_for_status()
    except requests.HTTPError:
        print("Api Request Error: Failed to get allowance.")
    else:
        data = response.json()
        print(f"\n  {BLUE}==========================={RESET}")
        print("     API Request Allowance   ")
        print(f"  {BLUE}==========================={RESET}")
        print("    Used:", data["allowance"]["count"], "/", data["allowance"]["limit"])
        print("    Allowed:", data["allowance"]["limit"] - data["allowance"]["count"])
        print(f"  {BLUE}==========================={RESET}\n")


if __name__ == "__main__":
    main()
