import QtQuick
import QtQuick.Window
import QtQuick.Controls

Window {
    width: 640
    height: 480
    visible: true
    title: qsTr("PSI Saleae Analyzátor")
    visibility: "Maximized"

    Image {
        id: psi_logo
        source: "./img/psi_logo.png"
        fillMode: Image.PreserveAspectFit
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.max(parent.width / 15, 500)
        height: Math.max(parent.height / 15, 100)
        antialiasing: true
        anchors.margins: 30
    }

    Rectangle {
        id: app_label
        width: Math.max(parent.width / 15, 500)
        height: Math.max(parent.height / 15, 100)
        color: "#6CB12F"
        antialiasing: true
        radius: Math.max(parent.height / 55, 20)
        anchors.top: psi_logo.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.margins: 30

        Text {
            id: app_label_text
            text: qsTr("Automatizovaná Analýza")
            anchors.centerIn: app_label
            color: "white"
            font.pointSize: Math.min(parent.width / 15, 28)
        }
    }



    RoundButton {
        id: start_measureing_button
        width: Math.max(parent.width / 10, 170)
        height: Math.max(parent.height / 14, 60)
        text: qsTr("Spustit Měření")

        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: parent.height / 14

        background: Rectangle {
            color: hover_area.containsMouse ? "#0a4a14" : "#6CB12F"
            radius: app_label.radius
        }

        MouseArea {
            id: hover_area
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                console.log("Button clicked!")
            }
        }

        font.pointSize: Math.min(parent.width / 40, 16)
        palette.buttonText: "white"
    }
}
