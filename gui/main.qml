import QtQuick
import QtQuick.Window
import QtQuick.Controls 2.15

Window {
    width: 320
    height: 320
    color: "#228b22"
    visible: true
    title: qsTr("SALEAE testing tool")

    Button {
        contentItem: Text {
                text: "test"
                font: parent.font
                horizontalAlignment : Text.AlignHCenter
            }
        palette.buttonText: "black"
        onClicked: console.log("smrdi ti pelecscscs")
    }

    Button {
        id: button
        contentItem: Text {
            text: "Align me to the center"
            horizontalAlignment : Text.AlignHCenter
        }
        background: Rectangle {
                    color: "grey"
                    radius: 5
                    border.color: "black"
                    border.width: 1
                }
        width: parent.width
        height: 30
        flat: true
        onClicked: {
            console.log("You clicked me")
        }
    }

}
