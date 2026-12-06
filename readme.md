# Automated Creation of Informatics Europe Data Reports

This repository will contain the code and documentation for the bachelor thesis project focused on the automated creation of graphs from configuration file and data files with a GUI also allowing to embed those graphs in a Word document. The project is intended for use by Informatics Europe, but may be adapted for use by anyone.

## Project Overview

The project is split into three main parts:

1. **Graph Generation Tool**: This tool takes a configuration file (or files) and data files as input, and generate graphs based on the specified parameters.

1. **Graph Embedding Tool**: This tool takes the generated graphs and embeds them into a Word document, allowing for easy report creation.

1. **GUI**: This is a graphical user interface that allows users to interact with the other two tools and manage their data.

## Getting Started

Before you begin, ensure you have the following prerequisites installed on your system:

- Python 3.11 or higher
- some way to install Python packages (e.g., pip or uv)

### Installation

Install the required Python packages using pip:

```bash
pip install -r deps.txt
```

or

```bash
uv install -r deps.txt
```

This should be enough to get the graph generator and the embedding tool working. You may run them from the command line like so:

```bash
python -m graph_generator.main
```

or

```bash
uv run -m graph_generator.main
```

and

```bash
python -m word_replace.main
```

or

```bash
uv run -m word_replace.main
```

To run the GUI, you also need to build it first. It is written in Flet, so you can build it like so:

```bash
flet build linux
```

or

```bash
uv run flet build linux
```

Change `linux` to your operating system if you are not on Linux. After building, you can run the GUI like so:

```bash
python -m main
```

or

```bash
uv run -m main
```
