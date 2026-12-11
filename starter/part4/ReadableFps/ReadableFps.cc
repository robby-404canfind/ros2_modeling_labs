#include <atomic>
#include <QElapsedTimer>
#include <QPointer>
#include <QQuickItem>
#include <QTimer>
#include <gz/gui/Application.hh>
#include <gz/gui/GuiEvents.hh>
#include <gz/gui/MainWindow.hh>
#include <gz/gui/Plugin.hh>
#include <gz/plugin/Register.hh>

namespace course
{
class ReadableFps final : public gz::gui::Plugin
{
  protected: void LoadConfig(const tinyxml2::XMLElement *) override
  {
    this->title = "Readable FPS";
    auto *window = gz::gui::App()->findChild<gz::gui::MainWindow *>();
    if (!window)
      return;

    this->label = this->PluginItem();
    window->installEventFilter(this);
    this->clock.start();
    connect(&this->sample, &QTimer::timeout, this, &ReadableFps::Update);
    this->sample.start(1000);
  }

  private: bool eventFilter(QObject *, QEvent *event) override
  {
    // Count GUI render events, including frames drawn while physics is paused.
    if (event->type() == gz::gui::events::Render::kType)
      this->frames.fetch_add(1, std::memory_order_relaxed);
    return false;
  }

  private: void Update()
  {
    const auto count = this->frames.exchange(0, std::memory_order_relaxed);
    const auto ms = this->clock.restart();
    if (ms > 0 && this->label)
    {
      const auto fps = 1000.0 * count / ms;
      this->label->setProperty("text", QString::number(fps, 'f', 1) + " FPS");
    }
  }

  private: std::atomic<unsigned> frames{0};
  private: QElapsedTimer clock;
  private: QTimer sample;
  private: QPointer<QQuickItem> label;
};
}

GZ_ADD_PLUGIN(course::ReadableFps, gz::gui::Plugin)
