#!/usr/bin/env python3

# Copyright © 2021-2022 Helmholtz Centre Potsdam GFZ German Research Centre for
# Geosciences, Potsdam, Germany
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not
# use this file except in compliance with the License. You may obtain a copy of
# the License at
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations under
# the License.
"""
This is the module to provide
an interface and some implementations
for accesing intensity data
either using dicts with lists
or using dataframes or others.


The commom protocol is to support the following methods:

- get_list_x_coordinates():
  Returns a list / series / array of x coordinates
- get_list_y_coordinates():
  Same for the y coordinates
- get_data_columns():
  String list with the names of the columns to read from.
- get_value_for_column_and_index(column, index):
  Reads the value for the column and the index.
  The index will be given by the ckd tree search in the
  intensity provider classes.
- get_unit_for_column_and_index(column, index):
  Similar to te get_value_for_column_and_index method,
  but returns the unit. Can ignore the index if it is the
  same for the whole dataset.
"""

import re

import geopandas as gpd
import numpy as np
import pandas as pd

from pyproj.crs.crs import CRS


class CentroidMixin:
    """Mixin to get the centroids of a geodataframe."""

    def _get_centroid(self, gdf):
        # The most common thing is that we just get points as default.
        # In this case we just can return the points as we got them.
        if gdf["geometry"].apply(lambda x: x.geom_type == "Point").all():
            return gdf["geometry"]
        if gdf.crs and gdf.crs.is_geographic:
            # https://gis.stackexchange.com/a/401815
            # We get a deprecated warning when we try to
            # calculate the centroids for geographic coordinates.
            # We can switch to Equal Area Cylindrical projection
            # in order to get away with this warning.
            return gdf["geometry"].to_crs("+proj=cea").centroid.to_crs(gdf.crs)

        return gdf["geometry"].centroid


class GeopandasDataFrameWrapper(CentroidMixin):
    """
    Wraps a geopandas data frame
    to support the common intensity data protocol.
    This implementation uses prefixes for the value
    and unit columns.
    """

    def __init__(
        self,
        gdf,
        prefix_value_columns="value_",
        prefix_unit_columns="unit_",
    ):
        self._gdf = gdf
        self._prefix_value_columns = prefix_value_columns
        self._prefix_unit_columns = prefix_unit_columns

    def get_list_x_coordinates(self):
        """
        Returns a list / series / array of the x coordinates.
        """
        return self._get_centroid(self._gdf).x

    def get_list_y_coordinates(self):
        """
        Returns a list / series / array of the y coordinates.
        """
        return self._get_centroid(self._gdf).y

    def get_data_columns(self):
        """
        Returns a generator to go over all of the
        data columns for the intensity data.
        """
        for column in self._gdf.columns:
            if column.startswith(self._prefix_value_columns):
                column_without_prefix = re.sub(
                    r"^" + self._prefix_value_columns, "", column
                )
                yield column_without_prefix

    def get_value_for_column_and_index(self, column, index):
        """
        Returns the value for the column and the index.
        """
        value_column = self._prefix_value_columns + column
        series = self._gdf.iloc[index]
        return series[value_column]

    def get_unit_for_column_and_index(self, column, index):
        """
        Returns the unit for the column and the index.
        """
        unit_column = self._prefix_unit_columns + column
        series = self._gdf.iloc[index]
        return series[unit_column]


class GeopandasDataFrameWrapperWithColumnUnit(CentroidMixin):
    """
    Like the GeopandasDataFrameWrapper it
    wraps a geopandas dataframe, but
    this only cares about one single
    column
    """

    def __init__(self, gdf, column, name, unit):
        self._gdf = gdf
        self._column = column
        self._name = name
        self._unit = unit

    def get_list_x_coordinates(self):
        """
        Returns a list / series / array of the x coordinates.
        """
        return self._get_centroid(self._gdf).x

    def get_list_y_coordinates(self):
        """
        Returns a list / series / array of the y coordinates.
        """
        return self._get_centroid(self._gdf).y

    def get_data_columns(self):
        """
        Returns a generator to go over all of the
        data columns for the intensity data.
        """
        yield self._name

    def get_value_for_column_and_index(self, column, index):
        """
        Returns the value for the column and the index.
        """
        series = self._gdf.iloc[index]
        return series[self._column]

    def get_unit_for_column_and_index(self, column, index):
        """
        Returns the unit for the column and the index.
        """
        return self._unit


class RasterDataWrapper:
    """
    This is a wrapper to read the data from
    raster.

    It works by converting the raster to a dataframe
    and using the wrapper that exists therefore.

    In case that we get utm coordinates we may
    have to reproject the data to wgs84 in order to
    work property with it (as in the same way as
    with the shakemaps).
    """

    def __init__(
        self,
        raster,
        value_name,
        unit,
        input_epsg_code=None,
        usage_epsg_code="4326",
    ):
        dataframe = raster_to_dataframe(raster)
        geodataframe = gpd.GeoDataFrame(
            dataframe,
            geometry=gpd.points_from_xy(dataframe.x, dataframe.y),
        )
        if input_epsg_code is not None:
            geodataframe.crs = CRS.from_epsg(input_epsg_code)
            geodataframe = geodataframe.to_crs(epsg=usage_epsg_code)
        geodataframe["value_" + value_name] = geodataframe["value"]
        geodataframe["unit_" + value_name] = unit
        self._inner_data_wrapper = GeopandasDataFrameWrapper(geodataframe)

    def get_list_x_coordinates(self):
        """
        Returns a list / series / array of the x coordinates.
        """
        return self._inner_data_wrapper.get_list_x_coordinates()

    def get_list_y_coordinates(self):
        """
        Returns a list / series / array of the y coordinates.
        """
        return self._inner_data_wrapper.get_list_y_coordinates()

    def get_data_columns(self):
        """
        Returns a generator to go over all of the
        data columns for the intensity data.
        """
        return self._inner_data_wrapper.get_data_columns()

    def get_value_for_column_and_index(self, column, index):
        """
        Returns the value for the column and the index.
        """
        return self._inner_data_wrapper.get_value_for_column_and_index(
            column,
            index,
        )

    def get_unit_for_column_and_index(self, column, index):
        """
        Returns the unit for the column and the index.
        """
        return self._inner_data_wrapper.get_unit_for_column_and_index(
            column, index
        )


def raster_to_dataframe(dataset):
    """Helper function to covnert a rasterio dataset to a dataframe."""
    data = dataset.read()
    transform = dataset.transform
    n_values = data.shape[1] * data.shape[2]
    values = np.zeros(n_values)
    xs = np.zeros(n_values)
    ys = np.zeros(n_values)

    counter = 0
    for i in range(data.shape[1]):
        for j in range(data.shape[2]):
            x, y = dataset.xy(i, j)
            value = data[0, i, j]
            xs[counter] = x
            ys[counter] = y
            values[counter] = value
            counter += 1
    return pd.DataFrame({"value": values, "x": xs, "y": ys})


class DictWithListDataWrapper:
    """
    Wrapper for accessing the intensity data using
    a dict with lists for the data
    and an addtional dict for the units.
    """

    def __init__(self, data, units, possible_x_columns, possible_y_columns):
        self._data = data
        self._units = units

        self._x_column = None
        self._y_column = None

        for possible_column in possible_x_columns:
            if possible_column in self._data.keys():
                self._x_column = possible_column
                break

        assert self._x_column is not None

        for possible_column in possible_y_columns:
            if possible_column in self._data.keys():
                self._y_column = possible_column
                break

        assert self._y_column is not None

    def get_list_x_coordinates(self):
        """
        Returns a list / series / array of the x coordinates.
        """
        return self._data[self._x_column]

    def get_list_y_coordinates(self):
        """
        Returns a list / series / array of the y coordinates.
        """
        return self._data[self._y_column]

    def get_data_columns(self):
        """
        Returns a generator to go over all of the
        data columns for the intensity data.
        """
        for column in self._data.keys():
            if column != self._x_column:
                if column != self._y_column:
                    yield column

    def get_value_for_column_and_index(self, column, index):
        """
        Returns the value for the column and the index.
        """
        return self._data[column][index]

    def get_unit_for_column_and_index(self, column, index):
        """
        Returns the unit for the column and the index.
        This implementation ignores the index.
        """
        return self._units[column]
