# imports neccesary packages
import csv
import json
from pathlib import Path
import matplotlib.pyplot as plt
from functools import reduce

'''
python project
name: henley nichols
date: 12/1/2026
description: a python program to take user input or a file to track expenses and unusual expenses
'''

# Stores the default keywords associated with each expense category.
categories = {
    "transportation": ["gas", "repair", "service", "insurance", "transportation"],
    "entertainment": ["games", "movies", "entertainment"],
    "shopping": ["clothes", "jewelry", "shopping"],
    "food": ["restaurant", "groceries", "food"],
    "other": ["other"],
    "unusual": [],
    "monthly": []
}


# Creates a text file for each category if it does not already exist.
for category, words in categories.items():
    if not Path(f"{category}.txt").is_file():
        Path(f"{category}.txt").write_text(
            " ".join(words), encoding="utf-8"
        )


# Defines the expenses class, which stores and processes expense information.
class expenses:

    # Initializes the class with a list of expenses.
    def __init__(self, input_list):
        self.list = input_list

    # Creates an expenses object from a list entered by the user.
    @classmethod # initatlizes method as a class method
    def from_input(cls, input_list):
        return cls(input_list)

    # Reads expenses from a CSV file and converts them into a list.
    @classmethod # initatlizes method as a class method
    def from_csv_file(cls, filename):
        csv_data_list = []

        # Opens the CSV file and reads each row.
        with open(filename, "r", encoding="utf-8") as file:
            reader = csv.reader(file)

            for line in reader:
                if line:
                    # Separates the expense name from its amount.
                    category, amount = line[0].split(':')
                    csv_data_list.append(
                        [category.strip(), float(amount.strip())]
                    )

        # Returns an expenses object containing the imported data.
        return cls(csv_data_list)

    # Reads expenses from a JSON file and converts them into a list.
    @classmethod # initatlizes method as a class method
    def from_json_file(cls, filename):
        json_data_list = []

        # Opens the JSON file and loads its contents.
        with open(filename, "r", encoding="utf-8") as file:
            reader = json.load(file)

            for line in reader:
                # Separates the expense name from its amount.
                    category, amount = line.split(":")
                    json_data_list.append(
                    [category.strip(), float(amount.strip())]
                    )

        # Returns an expenses object containing the imported data.
        return cls(json_data_list)


    # Calculates the total amount spent in each expense category.
    def category_totals(self):

        # Creates a dictionary to store the total expenses for each category.
        total_dict = {
            "transportation": 0,
            "entertainment": 0,
            "shopping": 0,
            "food": 0,
            "other": 0
        }

        # Stores expenses that do not currently belong to a known category.
        unusual_expenses = []

        # Reads the keywords from each category text file.
        category_files = {
            category: Path(f"{category}.txt").read_text(
                encoding="utf-8"
            ).lower().split()
            for category in total_dict
        }

        # Reads the keywords already stored in the unusual expenses file.
        unusual = Path("unusual.txt").read_text(
            encoding="utf-8"
        ).lower().split()

        # Checks each expense to determine whether it belongs to a category.
        for category, amount in self.list:
            category = category.strip().lower() # gets category
            amount = float(amount) # makes amount a float

            found = False # sets found to false

            # stores categories with unknown or unexpected in the name
            if "unknown" in category or "unexpected" in category: # checks if words unknown or unexpected are in the category
                unusual_expenses.append([category, amount]) # appends category and amount to unusual_expenses
                continue

            # Checks whether the expense matches an existing category.
            for name, words in category_files.items():
                if any(word in category for word in words):
                    found = True
                    break

            # Adds expenses that do not match an existing category.
            if not found and category not in unusual:
                unusual_expenses.append([category, amount])

            # Keeps previously identified unusual expenses.
            elif category in unusual:
                unusual_expenses.append([category, amount])


        updated_unusual = [] # initalizes updated_unusual to be empty

        needs_cat = [] # initalizes needs_cat to be empty

        for category, amount in unusual_expenses:
            if "unknown" in category or "unexpected" in category:
                updated_unusual.append([category, amount])
            else:
                needs_cat.append([category, amount])

        # Only asks about expenses that need categorizing.
        if needs_cat:
            updated_unusual.extend(
            expenses.category_add(needs_cat)
            )

        # reopens the category files because the user may have added keywords.
        category_files = {
            category: Path(f"{category}.txt").read_text(
            encoding="utf-8").lower().split()
            for category in total_dict
        }

        # Reloads the unusual expense keywords.
        unusual = Path("unusual.txt").read_text(
            encoding="utf-8"
        ).lower().split()

        # Goes through every expense again and calculates category totals.
        for category, amount in self.list:
            category = category.strip().lower()
            amount = float(amount)

            # Finds which category contains a matching keyword.
            for name, words in category_files.items():
                if any(word in category.split() for word in words):

                    # Adds the expense amount to the appropriate category.
                    total_dict[name] += amount
                    break

        next_months = expenses.monthly_expenses(total_dict) 
        # Returns the unusual expenses and the calculated category totals.
        return updated_unusual, total_dict, next_months

   
    @staticmethod
    def monthly_expenses(dict):
        x = []
        y = []

    
        monthly_total = sum(dict.values()) # gets current months values
        y.append(monthly_total)

        with open("monthly.txt", "r", encoding="utf-8") as monthly_file: # opens monthly.txt as monthly_file
            for value in monthly_file: # gets each value in monthly_file
                    y.append(float(value)) # appends all current months expense values to y

        with open("monthly.txt", "w", encoding="utf-8") as monthly_file: # opens monthly.txt as monthly_file
            for value in y:
                monthly_file.write(f"{value}\n") # writes new values into the monthly.txt
        
        months = enumerate(y, start=1) # gets months based of number of y values

        for month, value in months: # gets each month and value from months 
            x.append(month) # appends the months to x

        n = len(x) # sets n equal to the length of x

        if n < 2: # checks if there is less than two months
            print("\nNot enough months to provide accurate predictions.")
            return # returns nothing

        y_mean = sum(y) / n # calculates y_mean
        x_mean = sum(x) / n # calculates x_mean

        numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n)) # calculates the numerator

        denominator = sum((value - x_mean) ** 2 for value in x ) # calculates the denominator
    

        if denominator == 0: # checks if denominator equals zero
            print("\nNot enough months provided to get accurate data") # prints message
            return # returns nothing

        # Calculate slope and intercept
        slope = numerator / denominator
        intercept = y_mean - slope * x_mean

        # Predict next month's expenses
        prediction = slope * (n + 1) + intercept
        prediction = max(0.0, prediction) # makes sure prediction doesnt equal zero

        print(f"\nNext month's predicted expenses: ${prediction:.2f}") # prints prediction

        return prediction #returns prediction

    # Allows the user to assign unknown expenses to a category.
    @staticmethod # initalizes method as a static method
    def category_add(expense_list):
        updated_unusual = []

        # Reads the expenses that are unusual.
        unusual = Path("unusual.txt").read_text(
            encoding="utf-8"
        ).lower().split()

        # Goes through each expense that needs to be categorized.
        for category, cost in expense_list:

            # Prevents the program from asking about an unusual expense that has already been found
            if category.lower() in unusual:
                updated_unusual.append([category, cost]) # appends category and cost to updated_unusual
                continue

            # Continues asking until the user enters a valid category.
            while True:
                new_cat = input(
                    f"What should {category} belong to "
                    "[transportation, entertainment, shopping, "
                    "food, other, or unknown]? "
                ).lower().strip()

                # checks which category file should receive the expense.
                match new_cat:

                    case "transportation":
                        append_file("transportation.txt", category) # appends category to transportation.txt
                        break

                    case "entertainment":
                        append_file("entertainment.txt", category) # appends category to entertainment.txt
                        break

                    case "shopping":
                        append_file("shopping.txt", category) # appends category to shopping.txt
                        break

                    case "food":
                        append_file("food.txt", category) # appends category to food.txt
                        break

                    case "other":
                        append_file("other.txt", category) # appends category to other.txt
                        break

                    # Saves unknown expenses in unusual.txt and appends to updated_unusual
                    case "unknown":
                        append_file("unusual.txt", category)
                        updated_unusual.append([category, cost])
                        break

                    # Displays an error if the user enters an invalid category.
                    case _:
                        print("Invalid category. Please re-input")

        # Returns the list of expenses that remain unusual.
        return updated_unusual


    # Creates a pie chart showing the percentages of expenses in each category.
    @staticmethod # initalizes the method as a static methpd
    def visualization_of_expenses(expense_dict):

        fixed_dict = {
            category: total
            for category, total in expense_dict.items()
            if total != 0
        } # Removes categories with no total

        # Stops the function if there are no expenses to display.
        if not fixed_dict: # checks if fixed_dict doesnt exist
            print("\nNo expenses to visualize.")
            return # returns nothing

        # Creates a pie chart using the category totals.
        plt.pie(
            fixed_dict.values(), # gets the values from fixed_dict
            labels=fixed_dict.keys(), # gets the keys from fixed_dict
            autopct='%1.1f%%', # displays the percentage of each category.
            startangle=90 # gives the starting angle for the pie chart
        )

        plt.title("Monthly Expenses") # adds a title
        plt.show() # shows the pie chart


# Adds a new expense to an existing category text file.
def append_file(filename, input_value):

    # Reads the existing values to prevent duplicates from being entered into the file.
    existing = Path(filename).read_text(
        encoding="utf-8"
    ).lower().split() 

    # Only adds the value if it is not already stored in the file.
    if input_value.lower() not in existing: # checks if input_value doesnt exists
        with open(filename, "a", encoding="utf-8") as output_file: # opens a file as output_file
            output_file.write(f" {input_value}") # writes the value into the file


# Determines whether the user wants to import a file or enter expenses by hand.
def user_choice(yes_or_no):
    global monthly # initalizes monthly to be global

    # If the user chooses yes, asks for a file to import.
    if yes_or_no.lower() == 'y': # checks if user inputs y
        filename = input("Please drag and drop file from file system: ") 

        if filename.endswith(".csv"): # checks if the file provided end in csv
            monthly = expenses.from_csv_file(filename) # creates an expenses object from a csv file

        elif filename.endswith(".json"): # checks if the file provided ends in json
            monthly = expenses.from_json_file(filename) # creates a expenses object from a json file

        # Displays an error if the file type is not supported by the program.
        else:
            print("Unsupported file type.")
            return user_choice(
                input("Please enter [y/n]: ") # asks for user to reinput y or n
            )

    # If the user chooses no, the user to input expenses manually.
    elif yes_or_no.lower() == 'n':
        input_list = [] # initalizes input_list
        value = 1 # initalizes value as 1

        # Continues to collect expenses until the user types end.
        while True:

            # Determines the correct ending for the expense number based on the number.
            if 11 <= value % 100 <= 13:
                ending = "th"
            else:
                match value % 10:
                    case 1:
                        ending = "st"
                    case 2:
                        ending = "nd"
                    case 3:
                        ending = "rd"
                    case _:
                        ending = "th"

            # Requests user to input an expense in category: amount format.
            expense = input(
                f"Enter the {value}{ending} expense in "
                "[type: amount] format or type end to stop: "
            )

            # Stops collecting expenses when the user types end.
            if expense.lower() == "end":
                break

            # Attempts to separate the expense name and amount from user input.
            try:
                category, amount = expense.split(':') # splits expense variable into category and amount
                float(amount.strip()) # turns amount into a float

                input_list.append(
                    [category.strip(), amount.strip()] # appends user inputed value into the input_list
                )

                value += 1 # adds one to value

            # Displays an error if the expense is entered incorrectly.
            except ValueError: 
                print("Invalid input. Please use [category: amount].") # asks user to use correct format

        # Creates an expenses object from the users manually entered expenses.
        monthly = expenses.from_input(input_list)

    # Handles user invalid yes or no responses.
    else:
        print("Invalid input.") # prints invalid input
        return user_choice(
            input("Please enter [y/n]: ") # asks user to either input y or n
        )

    # Calculates the category totals and returns the results from the function.
    return monthly.category_totals()


# prompts the user on whether they want to import an expense file or just use text input.
yes_or_no = input("Would you like to use a file? [y/n]: ")

# Gets both the unusual and totals from the users selected input method.
unusual, totals, prediction = user_choice(yes_or_no)


# Displays the total amount spent in each category.
print("\nCategory Totals:")

for category, total in totals.items(): # splits each totals object into the category along with the totals
    print(f"{category}: ${total:.2f}") # prints in the correct format


# Displays any expenses that were classified as unusual.
print("\nUnknown Expenses:")

if unusual: # checks if unusual list exists
    for name, amount in unusual: # splits unusual into name and amount
        print(f"{name}: ${amount:.2f}") # prints in correct format
else:
    print("No unusual expenses this month") # prints if unusual doesnt exist

# Creates and displays a pie chart of the monthly expense totals using visualization of expenses method.
expenses.visualization_of_expenses(totals)
