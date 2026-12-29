# rvt-matf26-charging-map
Project for course Cloud Application Development (Amazon Services) hosted by Rivian

Project is tested on Windows 10.

Project uses data from the [Open Charge Map](https://openchargemap.org/).

Project uses [MiniStack](https://github.com/ministackorg/ministack) which emulates AWS services.

You can use StackDeck web console to see what you deployed to MiniStack via http://localhost:4577.


Before launching the project:

    1. Visit the Open Charge Map website
    
    2. Generate your API key (keep it private)
    
    3. Create .env file using .env.example file as a template
    
    4. Paste your API key in the designated spot in the .env file
    


Launching via Windows PowerShell:

    1. Start Docker Desktop
    
    2. Navigate to the project directory
    
    3. Start Docker containers with command:
        docker compose up -d
        
    4. Activate the project's Python virtual environment with command: 
        .\bin\activate.ps1
        
    5. Install npm packages with command: 
        .\bin\npm install
        
    6. Deploy the backend and required resources to the local MiniStack environment with command:
        .\bin\npm run deploy

    7. Sync the chargers manually with command:
        .\bin\npm run invoke syncChargers
        
    8. Upload frontend files to the S3 bucket and generate the URL for the project with command:
        .\bin\npm run upload
        
    9. Copy the generated URL and paste it in the browser to open the application
    
    10. When you are done, close the application and stop Docker containers with command:
        docker compose down


Summary commands and additional commands:

    - docker compose up - starts Docker containers in the foreground mode
    
    - docker compose up -d - starts Docker containers in the background
    
    - docker compose down - stops Docker containers and networks
    
    - .\bin\activate.ps1 - activates project's Python virtual environment
    
    - .\bin\npm install - installs npm packages
    
    - .\bin\npm run deploy - deploys Lambda functions and other required resources to the local MiniStack environment
    
    - .\bin\npm run upload - uploads frontend files to the S3 bucket and generates the application's URL
    
    - .\bin\npm run url - displays the API endpoint URL needed to construct the application's URL
    
    - .\bin\npm run invoke -- <function_name> - manually invokes Lambda function
    

