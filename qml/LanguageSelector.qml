/* -*- coding: utf-8-unix -*-
 *
 * Copyright (C) 2021 Rinigus
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>.
 */

import QtQuick 2.0
import pm.platform 1.0

ComboBoxPL {
    id: comboBox
    label: app.tr("Language")
    model: []

    property string key
    property var languages // has to be set on construction

    property var _keysByName

    Component.onCompleted: {
        var s = [], p = [];
        _keysByName = {};
        for (var i=0; i < languages.length; i++) {
            var name = languages[i].name;
            _keysByName[name] = languages[i].key;
            if (languages[i].no_sort)
                p.push(name);
            else
                s.push(name);
        }
        s.sort();
        p = p.concat(s);
        model = p;

        // as ancient Qt used by SFOS is unaware of findIndex
        var index = -1;
        for (var i=0; i < languages.length && index < 0; i++)
            if (languages[i].key === key)
                index = i;
        // TODO: replace with the implementation for newer Qt
        //            var index = languages.findIndex(function (l) { return l.key === key; } );

        if (index < 0)
            index = 0;

        comboBox.currentIndex = model.indexOf(languages[index].name);
    }
    onCurrentIndexChanged: {
        if (comboBox.currentIndex < 0) return;
        var name = model[comboBox.currentIndex];
        if (_keysByName.hasOwnProperty(name))
            key = _keysByName[name];
    }
}
