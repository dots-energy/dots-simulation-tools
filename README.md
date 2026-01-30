Scripting to queue simulations to the simulation orchestrator.

Here `{URL_TO_SO_API}` is the url to the simulation orchestrator API, `{USERNAME}` is the username of the simulation api, `{PASSWORD}` is the password of the simulation api. 

Usage:

`python queue_simulations.py "{URL_TO_SO_API}" -i "{PATH_TO_EXCEL}" -u {USERNAME} -p {PASSWORD}`

Alternatively you can use a custome base64 encoder as python's encoder does not always yield a correctly encoded base64 string. In order to use a custom encoder use the following command:

`python queue_simulations.py "{URL_TO_SO_API}" -i "{PATH_TO_EXCEL}" -u {USERNAME} -p {PASSWORD} -e {PATH_TO_CUSTOM_ENCODER}`

In this case `{PATH_TO_CUSTOM_ENCODER}` is the path to an executable that takes a file path as first and only argument and outputs the contents of that file as a base64 encoded string.

Where `{PATH_TO_EXCEL}` is the path to an excel file containing the simulation parameters. The excel file should have a specific format, see the `simulations._example.xlsx` file for an example of the format.

Are you just interested in the status of the simulations in the simulation orchestrator? Then use the follwing command: 

`python queue_simulations.py "{URL_TO_SO_API}" --liststatus -u {USERNAME} -p {PASSWORD}` 

This will output a list with the simulation name, id and status.
