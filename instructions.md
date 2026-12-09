Claude Instructions


Build and deploy a small uptime checker.
A user should be able to submit a URL. The app checks whether that URL is responding, records the outcome, and shows the history of checks that have been run.
Deploy it somewhere I can open in my own browser.


I want to build a simple uptime checker. 

Functional requirements:
• The app should be able to accept a URL from the user, responds with a proper output, its status , what the url actually fetches.
• The app should show the history of the checks that have been run.
• We don't have to integrate  it to DB as of now, well go with the In-memory storage using a data structure.
• The app should be deployed so that I can be opened and runnable on any ones browser.
• The front end can be a simple static html page with minimal css for styling.
• The api deign should be done with proper status code, with appropriate error message.

Instruction to claude:
• Well build module by module, first deploying a skeleton of the app on render, then push/ add each feature.
• you should ask my permission of what you gonna do before writing the code. 
• There shouldn't be any dead codes in the app, every function, method have to be used in the project
