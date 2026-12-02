# Setup

For deus we use python3 and a virtual environmoment.
While you could use the venv module directly & install the dependencies
from the `requirements.txt`, we suggest that you use the 
`docker-compose-dev.yml` in order to develop the code.

Build the docker image:
```shell
docker-compose -f docker-compose-dev.yml build
```

Start the container:
```shell
docker-compose -f docker-compose-dev.yml up
```


Notice: This command will block your terminal as long as the container
runs. If you don't want that, you can add the `-d` flag at the end of the
command. When your terminal is blocked due to the `up` command, you
need to execute the other commands in another terminal.


Enter the shell:
```shell
docker exec -ti deus bash
```

And then you can run the tests inside this shell:

```shell
pytest
```

All the tests should pass.

Alternative:

```shell
python3 -m venv venv
source venv/bin/activate
pip install -r requirements_lock.txt
```

You now can go one with an [example run](RunExample.md) or read [how deus works](HowDoesItWorks.md).
