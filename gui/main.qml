import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Dialogs
import QtQuick.Layouts 1.3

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
        anchors.centerIn: parent
        width: Math.max(parent.width / 4, 600)
        height: Math.max(parent.height / 4, 500)
        antialiasing: true
        anchors.margins: 30
    }

    Rectangle {
        id: app_label
        width: Math.min(parent.width / 3, 500)
        height: Math.min(parent.height / 6, 100)
        color: "#6CB12F"
        antialiasing: true
        radius: Math.max(parent.height / 55, 20)
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.margins: 30

        Text {
            id: app_label_text
            text: qsTr("Automatizovaná Analýza")
            anchors.centerIn: app_label
            color: "black"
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
        anchors.margins: parent.height / 60

        background: Rectangle {
            color: start_measuring_button_mouse_area.containsMouse ? "#0a4a14" : "#6CB12F"
            radius: app_label.radius
        }

        MouseArea {
            id: start_measuring_button_mouse_area
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                console.log("spustit mereni tlacitko zmacknuto")
            }
        }

        font.pointSize: Math.min(parent.width / 40, 16)
        palette.buttonText: "black"
    }

    RoundButton {
        id: save_what_button
        width: Math.max(parent.width / 10, 170)
        height: Math.max(parent.height / 14, 60)
        text: qsTr("Ukládání měření")

        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: parent.height / 60

        background: Rectangle {
            color: save_what_button_mouse_area.containsMouse ? "#0a4a14" : "#6CB12F"
            radius: app_label.radius
        }

        MouseArea {
            id: save_what_button_mouse_area
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                console.log("tlacitko ukladani mereni onclicked")
            }
        }
        font.pointSize: Math.min(parent.width / 40, 16)
        palette.buttonText: "black"
    }

    RoundButton {
        id: software_iformation_button
        width: Math.max(parent.width / 8, 200)
        height: Math.max(parent.height / 14, 60)
        text: qsTr("Informace o aplikaci")

        anchors.left: parent.left
        anchors.top: parent.top
        anchors.margins: parent.height / 60

        background: Rectangle {
            color: software_iformation_button_mouse_area.containsMouse ? "#0a4a14" : "#6CB12F"
            radius: app_label.radius
        }
        Component {
            id: software_iformation_component
            ApplicationWindow {
                id: software_iformation_window
                title: "software inforamce"
                width: 736
                height: 736
                visible: true
                flags: Qt.Window | Qt.WindowFixedSize

                property var imageList: [
                    "img/kitty1.jpg",
                    "img/kitty2.jpg",
                    "img/kitty3.jpg",
                    "img/kitty4.jpg",
                    "img/kitty5.jpg",
                    "img/kitty6.jpg",
                    "img/kitty7.jpg",
                    "img/kitty8.jpg",
                    "img/kitty9.jpg",
                    "img/kitty10.jpg"
                ]

                function getRandomImage() {
                    var index = Math.floor(Math.random() * imageList.length)
                    return imageList[index]
                }

                Image {
                    id: background_image
                    anchors.fill: parent
                }

                MouseArea {
                    id: click_area
                    anchors.fill: parent
                    onClicked: {
                        background_image.source = getRandomImage()
                    }
                }

                GridLayout {

                    anchors.fill: parent
                    anchors.margins: 10
                    columns: 2
                    rows: 4

                    Rectangle{
                        id: label1_background
                        color: "white"
                        opacity: 0.9
                        radius: 8
                        width: version_label.width + 20
                        height: version_label.height + 10
                        Layout.row: 0
                        Layout.column: 0

                        Label {
                            id: version_label
                            text: qsTr("Verze aplikace:")
                            font.pixelSize: 22
                            font.italic: true
                        }
                    }

                    Rectangle{
                        id: label2_background
                        color: "white"
                        opacity: 0.9
                        radius: 8
                        width: version_number.width + 20
                        height: version_number.height + 10
                        Layout.row: 0
                        Layout.column: 1

                        Text {
                            id: version_number
                            text: "1.0.0"
                            font.pixelSize: 22
                            font.italic: true
                        }
                    }

                    Rectangle{
                        id: label3_background
                        color: "white"
                        opacity: 0.9
                        radius: 8
                        width: autor_label.width + 20
                        height: autor_label.height + 10
                        Layout.row: 1
                        Layout.column: 0
                        Label {
                            id:autor_label
                            text: qsTr("Autor:")
                            font.pixelSize: 22
                            font.italic: true
                        }
                    }

                    Rectangle{
                        id: label4_background
                        color: "white"
                        opacity: 0.9
                        radius: 8
                        width: autor_text.width + 20
                        height: autor_text.height + 10
                        Layout.row: 1
                        Layout.column: 1
                        Text {
                            id:autor_text
                            text: "Oliver Plíšek"
                            font.pixelSize: 22
                            font.italic: true
                        }
                    }
                    Rectangle{
                        id: label5_background
                        color: "white"
                        opacity: 0.9
                        radius: 8
                        width: description_label.width + 20
                        height: description_label.height + 10
                        Layout.row: 2
                        Layout.column: 0
                        Label {
                            id:description_label
                            text: qsTr("Popis:")
                            font.pixelSize: 22
                            font.italic: true
                        }
                    }

                    Rectangle{
                        id: label6_background
                        color: "white"
                        opacity: 0.9
                        radius: 8
                        width: description_text.width + 20
                        height: description_text.height + 10
                        Layout.row: 2
                        Layout.column: 1
                        Text {
                            id:description_text
                            text: qsTr("Tato aplikace slouží k analýze dat pomocí zařízení <br>Saleae Logic 2.<br>
                            Konfigurační soubor není potřeba zadávat,<br>
                            je automaticky generovaný při prvním spuštění měření.<br>
                            Doporučuji konfigurační soubor upravovat pouze<br>
                            když jsou některé druhy měření zbytečné. => <br>UŠETŘENÍ ČASU

                            ")
                            font.pixelSize: 22
                            font.italic: true
                            wrapMode: Text.Wrap
                        }
                    }


                    Button {
                        text: qsTr("Zavřít")
                        Layout.row: 3
                        Layout.column: 0
                        Layout.columnSpan: 2
                        Layout.alignment: Qt.AlignCenter
                        onClicked: software_iformation_window.close()
                    }
                }
            }
        }

        MouseArea {
            id: software_iformation_button_mouse_area
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                console.log("tlacitko software_iformation_button onclicked")
                var window = software_iformation_component.createObject(parent)
                window.visible = true
                if (window === null) {
                            console.error("Chyba při vytváření ApplicationWindow.")
                }
            }
        }

        font.pointSize: Math.min(parent.width / 40, 16)
        palette.buttonText: "black"
    }

    Rectangle{
        id:file_name_rectangle
        border.color: "black"
        radius: 5
        width: 160
        height: 35
        anchors.bottom: file_browser_button.bottom
        anchors.left: parent.left
        anchors.leftMargin: parent.height / 60
        anchors.bottomMargin: 30

        Text{
            id:file_name
            text: qsTr("Najdi svůj vlastní konfigurák")
            anchors.centerIn: file_name_rectangle

        }
    }

    Button {
        id:file_browser_button
        text: "Hledat"
        onClicked: {
            fileDialog.open()
        }
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.margins: parent.height / 60
    }
    function basename(str)
    {
        return (str.slice(str.lastIndexOf("/")+1))
    }

    FileDialog {
        id: fileDialog
        title: "Choose a file"
        nameFilters: ["JSON files (*.json)", "All files (*)"]
        onAccepted: {
            console.log("Selected file path:", basename(selectedFile.toString()))
            console.log("Accepted, file name:", basename(selectedFile.toString()))
            file_name.text = basename(selectedFile.toString())
        }
    }
}
