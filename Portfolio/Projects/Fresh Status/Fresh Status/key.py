
def find_group(name):
    name = name.lower()
    storage_dates = {}
    
    # Read Groups.txt to get expiration dates
    with open('Groups.txt', 'r') as f:
        for line in f:
            if line.strip():
                # Check if this line has product info
                if '[' in line and ':' in line:
                    group_info = line.strip('[]').split(':')
                    if len(group_info) < 2:
                        continue
                        
                    group_name = group_info[0].strip("'")
                    dates_info = group_info[1].strip()
                    
                    if group_name.lower() in name:
                        print(f"DEBUG - Product '{name}' matched with group '{group_name}'")
                        # Parse different storage options
                        storage_options = dates_info.split('.')
                        for option in storage_options:
                            option = option.strip()
                            if 'if' in option:
                                # Extract the condition (e.g., "refrigerated after opening")
                                condition_part = option.split('if')[1].strip()
                                
                                # Extract the time period (e.g., "3 - 4 Months")
                                time_part = option.split('if')[0].strip()
                                
                                # Parse the days value
                                days = parse_time_to_days(time_part)
                                
                                if days > 0:
                                    storage_dates[condition_part] = days
                                    print(f"DEBUG - Storage option: {condition_part}, Days: {days}")
                        
                        if storage_dates:
                            return storage_dates
    
    # Fallback food groups
    food_groups = {
        'Dry Pasta': {
            'keywords': ['elbow pasta', 'dry macaroni', 'penne', 'spaghetti', 'rotini'],
            'expiration': [730]  # 2 years
        },
        'Mac and Cheese': {
            'keywords': ['mac and cheese', 'kraft dinner', 'velveeta shells'],
            'expiration': [365]  # 1 year
        },
        'Fresh Fruits': {
            'keywords': ['apple', 'banana', 'orange', 'fresh fruit'],
            'expiration': [7]  # 1 week
        },
        'Canned Fruits': {
            'keywords': ['canned peaches', 'canned pineapple', 'fruit cocktail'],
            'expiration': [730]  # 2 years
        },
        'Fresh Vegetables': {
            'keywords': ['fresh carrot', 'lettuce', 'broccoli'],
            'expiration': [7]  # 1 week
        },
        'Frozen Vegetables': {
            'keywords': ['frozen peas', 'frozen corn', 'frozen vegetable'],
            'expiration': [180]  # 6 months
        },
        'Dairy - Milk': {
            'keywords': ['milk', 'dairy milk'],
            'expiration': [14]  # 2 weeks
        },
        'Dairy - Cheese': {
            'keywords': ['cheese', 'cheddar', 'mozzarella'],
            'expiration': [28] # 4 weeks
        },
        'Dairy - Yogurt': {
            'keywords': ['yogurt', 'greek yogurt'],
            'expiration': [14] # 2 weeks
        },
        'Dairy - Butter': {
            'keywords': ['butter'],
            'expiration': [90] # 3 months
        },
        'Dairy - Whipped Cream': {
            'keywords': ['whipped cream'],
            'expiration': [7] # 1 week
        },
        'Bread': {
            'keywords': ['bread', 'rolls', 'buns'],
            'expiration': [7]  # 1 week
        },
        'Meat - Beef': {
            'keywords': ['beef', 'steak', 'ground beef', 'roast beef'],
            'expiration': [5]  # 5 days
        },
        'Meat - Pork': {
            'keywords': ['pork', 'ham', 'bacon', 'sausage'],
            'expiration': [7]  # 1 week
        },
        'Meat - Poultry': {
            'keywords': ['chicken', 'turkey', 'duck'],
            'expiration': [4]  # 4 days
        },
        'Meat - Fish': {
            'keywords': ['fish', 'salmon', 'tuna', 'tilapia'],
            'expiration': [2]  # 2 days
        }
    }

    name_lower = name.lower()
    for group, info in food_groups.items():
        if any(keyword in name_lower for keyword in info['keywords']):
            return info['expiration']
    return "No Group Found"

def parse_time_to_days(time_str):
    """
    Convert a time string like "3 - 4 Months" or "1 - 2 Years" to days
    Taking the average of the range
    """
    try:
        # Handle cases like "Indefinitely"
        if "indefinitely" in time_str.lower():
            return 36500  # "indefinite" period
            
        # Extract numbers from the string
        import re
        numbers = re.findall(r'\d+', time_str)
        
        if not numbers:
            return 0
            
        # If there's a range, take the average
        if len(numbers) >= 2:
            avg_value = (int(numbers[0]) + int(numbers[1])) / 2
        else:
            avg_value = int(numbers[0])
        
        # Convert to days based on units
        time_str = time_str.lower()
        if "day" in time_str:
            return avg_value
        elif "week" in time_str:
            return avg_value * 7
        elif "month" in time_str:
            return avg_value * 30
        elif "year" in time_str:
            return avg_value * 365
        else:
            return avg_value  # Default to days if no unit specified
    except Exception as e:
        print(f"Error parsing time: {e}")
        return 0