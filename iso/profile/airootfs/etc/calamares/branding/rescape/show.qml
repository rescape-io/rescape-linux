import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    // Slides have margins, which would otherwise show as a white frame.
    Rectangle {
        anchors.fill: parent
        z: -1
        color: "#04070a"
    }
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#04070a"
            Column {
                anchors.centerIn: parent
                spacing: 24
                Image {
                    anchors.horizontalCenter: parent.horizontalCenter
                    source: "rescape-wordmark-dark.svg"
                    sourceSize.width: 280
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    color: "#c9d3d6"
                    font.pixelSize: 15
                    text: "Installing. A snapshot is taken before every system update."
                }
            }
        }
    }
}
