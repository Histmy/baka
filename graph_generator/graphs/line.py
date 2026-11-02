import seaborn as sns

from graph_generator.dto.ToGraph import ToGraph
from graph_generator.dto.toml import Graph
from graph_generator.graphs.conversions import (
    transform_four_axes,
    transform_three_axes,
    transform_two_axes,
)


def make_line_chart(data: ToGraph, config: Graph) -> None:
    match len(data.labels):
        case 1:
            ax = make_one_dimensional_chart(data, config)
        case 2:
            ax = make_two_dimensional_chart(data, config)
        case 3:
            ax = make_three_dimensional_chart(data, config)
        case _:
            raise ValueError("Data with more than 2 dimensions is not supported.")

    ax.set_ylim(config.min, config.max)

    if config.x_ticks_rotation is not None:
        ax.set_xticks(ax.get_xticks())  # Ensure ticks are set before rotating labels
        ax.set_xticklabels(ax.get_xticklabels(), rotation=config.x_ticks_rotation, rotation_mode="xtick")

    if config.highlight is not None:
        ax.axhline(config.highlight, color="orange", linestyle="-")

    ax.set_xlabel(config.x_description if config.x_description is not None else "")
    ax.set_ylabel(config.y_description if config.y_description is not None else "")


def make_one_dimensional_chart(data: ToGraph, config: Graph):
    df = transform_two_axes(data)

    if config.x_axis is None:
        raise ValueError("x_axis must be specified for one-dimensional line chart.")

    if config.color_palette is not None:
        sns.set_palette(config.color_palette, n_colors=len(df[config.x_axis].unique()))

    return sns.lineplot(data=df, x=config.x_axis, y="y")


def make_two_dimensional_chart(data: ToGraph, config: Graph):
    df = transform_three_axes(data)

    if config.x_axis is None or config.color is None:
        raise ValueError("x_axis and color must be specified for two-dimensional line chart.")

    if config.color_palette is not None:
        sns.set_palette(config.color_palette, n_colors=len(df[config.color].unique()))

    return sns.lineplot(data=df, x=config.x_axis, y="y", hue=config.color)


def make_three_dimensional_chart(data: ToGraph, config: Graph):
    df = transform_four_axes(data)

    if config.x_axis is None or config.color is None or config.style is None:
        raise ValueError("x_axis, color and style must be specified for three-dimensional line chart.")

    if config.color_palette is not None:
        sns.set_palette(config.color_palette, n_colors=len(df[config.color].unique()))

    return sns.lineplot(data=df, x=config.x_axis, y="y", hue=config.color, style=config.style)
