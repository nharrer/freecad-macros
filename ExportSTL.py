# -*- coding: utf-8 -*-

import os

import FreeCAD
import FreeCADGui
import Mesh
import MeshPart
import Part
from PySide import QtGui

export_settings = [
    ["Super High", (0.005, 10)],
    ["High", (0.01, 15)],
    ["Med", (0.03, 20)],
    ["Low", (0.1, 25)],
]

STEP_BUTTON = "STEP"

def export():
    doc = FreeCAD.ActiveDocument
    if doc is None:
        raise RuntimeError("No active document found")

    selection = FreeCADGui.Selection.getSelection()
    if not selection:
        raise RuntimeError("No object selected")

    msgb = QtGui.QMessageBox()
    msgb.setWindowTitle("Export STL/STEP: Select Quality")
    text = "\n".join([f"{name}\t=>  Surface deviation: {linear_deflection}mm ,Angular deviation: {angular_deflection}°" for name, (linear_deflection, angular_deflection) in export_settings])
    text += f"\n{STEP_BUTTON}\t=>  Exact geometry, quality is selected in the slicer"
    msgb.setText(text)
    msgb.setIcon(QtGui.QMessageBox.Question)
    for name, _ in export_settings:
        msgb.addButton(name, QtGui.QMessageBox.AcceptRole)
    msgb.addButton(STEP_BUTTON, QtGui.QMessageBox.AcceptRole)
    msgb.addButton("Cancel", QtGui.QMessageBox.RejectRole)
    msgb.exec()

    msgbRep = msgb.clickedButton()
    is_step = msgbRep.text() == STEP_BUTTON
    (ld, ad) = (0, 0)
    for name, (linear_deflection, angular_deflection) in export_settings:
        if msgbRep.text() == name:
            ld = linear_deflection
            ad = angular_deflection / 180 * 3.14159265359
            break
    if ld == 0 and not is_step:
        return

    object = selection[0]

    dir = os.path.dirname(doc.FileName)
    path = os.path.join(dir, object.Label + (".step" if is_step else ".stl"))
    msg = f"{object.Label} ({object.Name}) to {os.path.basename(path)}"
    print("Exporting " + msg)

    if is_step:
        # Not ImportGui.export(): it drops the placement of a single object
        Part.getShape(object, "").exportStep(path)
    else:
        print(f"Linear Deflection: {ld}, Angular Deflection: {ad}")
        mesh = doc.addObject("Mesh::Feature","Mesh")
        part = object
        shape = Part.getShape(part,"")
        mesh.Mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=ld, AngularDeflection=ad, Relative=False)
        mesh.Label = object.Label + " (Meshed)"

        Mesh.export([mesh], path)
        doc.removeObject(mesh.Name)
        doc.recompute()

    QtGui.QMessageBox.information(None, "Success", "Exported " + msg)

if __name__ == "__main__":
    try:
        export()
    except Exception as e:
        QtGui.QMessageBox.critical(None, "Error", str(e))
