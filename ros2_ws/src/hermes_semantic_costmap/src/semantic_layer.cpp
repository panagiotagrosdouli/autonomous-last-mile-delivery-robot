#include <algorithm>
#include <cmath>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include "nav2_costmap_2d/layer.hpp"
#include "nav2_costmap_2d/layered_costmap.hpp"
#include "nav2_costmap_2d/cost_values.hpp"
#include "nav_msgs/msg/occupancy_grid.hpp"
#include "pluginlib/class_list_macros.hpp"

namespace hermes_semantic_costmap {
class SemanticLayer : public nav2_costmap_2d::Layer {
  using Grid = nav_msgs::msg::OccupancyGrid;
  std::mutex mutex_;
  Grid::ConstSharedPtr latest_, snapshot_;
  rclcpp::Subscription<Grid>::SharedPtr sub_;
  double timeout_{0.5};
  bool logged_state_{false}, previous_current_{false};
public:
  void onInitialize() override {
    auto node = node_.lock();
    if (!node) throw std::runtime_error("Costmap node unavailable");
    declareParameter("enabled", rclcpp::ParameterValue(true));
    declareParameter("topic", rclcpp::ParameterValue(std::string("/perception/semantic_grid")));
    declareParameter("timeout", rclcpp::ParameterValue(0.5));
    node->get_parameter(name_+".enabled", enabled_);
    node->get_parameter(name_+".timeout", timeout_);
    std::string topic; node->get_parameter(name_+".topic", topic);
    if (!std::isfinite(timeout_) || timeout_<=0) throw std::runtime_error("Invalid timeout");
    rclcpp::SubscriptionOptions options; options.callback_group=callback_group_;
    sub_=node->create_subscription<Grid>(topic, rclcpp::QoS(1).best_effort(),
      [this](Grid::ConstSharedPtr msg) {
        const auto & i=msg->info; const auto & q=i.origin.orientation;
        if (msg->header.stamp.sec < 0 || msg->header.stamp.nanosec >= 1000000000U ||
            (msg->header.stamp.sec == 0 && msg->header.stamp.nanosec == 0) ||
            std::any_of(msg->data.begin(), msg->data.end(), [](auto c){return c < -1 || c > 100;}) ||
            msg->header.frame_id!=layered_costmap_->getGlobalFrameID() ||
            i.width==0 || i.height==0 || !std::isfinite(i.resolution) || i.resolution<=0 ||
            !std::isfinite(i.origin.position.x) || !std::isfinite(i.origin.position.y) ||
            !std::isfinite(q.x) || !std::isfinite(q.y) || !std::isfinite(q.z) || !std::isfinite(q.w) ||
            std::abs(q.x)+std::abs(q.y)+std::abs(q.z)+std::abs(q.w-1)>1e-5 ||
            static_cast<size_t>(i.width)*i.height!=msg->data.size()) return;
        std::lock_guard<std::mutex> lock(mutex_);
        const auto now = clock_->now();
        const auto stamp = rclcpp::Time(msg->header.stamp,clock_->get_clock_type());
        if (stamp > now || (now-stamp).seconds() > timeout_) return;
        if (latest_) {
          const auto prior = rclcpp::Time(latest_->header.stamp,clock_->get_clock_type());
          if (prior <= now && stamp <= prior) return;
        }
        latest_=msg;
      }, options);
    current_=!enabled_;
  }
  void reset() override { std::lock_guard<std::mutex> lock(mutex_); latest_.reset(); current_=!enabled_; }
  bool isClearable() override { return true; }
  void updateBounds(double, double, double, double *min_x,double *min_y,double *max_x,double *max_y) override {
    if (!enabled_) return;
    { std::lock_guard<std::mutex> lock(mutex_); snapshot_=latest_; }
    current_=false;
    double age=-1.0;
    if(snapshot_){
      age=(clock_->now()-rclcpp::Time(snapshot_->header.stamp,clock_->get_clock_type())).seconds();
      current_=age>=0 && age<=timeout_;
    }
    if(!logged_state_ || current_!=previous_current_){
      auto node=node_.lock();
      if(node) RCLCPP_INFO(node->get_logger(), "Semantic grid current=%s received=%s age_s=%.3f limit_s=%.3f", current_?"true":"false", snapshot_?"true":"false", age, timeout_);
      logged_state_=true; previous_current_=current_;
    }
    // Full local window recomputation removes this layer's previous marks without
    // clearing obstacles from geometry/static layers. Use only a small local costmap.
    auto * map=layered_costmap_->getCostmap();
    *min_x=std::min(*min_x,map->getOriginX()); *min_y=std::min(*min_y,map->getOriginY());
    *max_x=std::max(*max_x,map->getOriginX()+map->getSizeInCellsX()*map->getResolution());
    *max_y=std::max(*max_y,map->getOriginY()+map->getSizeInCellsY()*map->getResolution());
  }
  void updateCosts(nav2_costmap_2d::Costmap2D & master, int min_i,int min_j,int max_i,int max_j) override {
    if(!enabled_ || !current_ || !snapshot_) return;
    const auto & grid=*snapshot_; const auto & info=grid.info;
    for(int y=std::max(0,min_j);y<std::min(max_j,static_cast<int>(master.getSizeInCellsY()));++y){
      for(int x=std::max(0,min_i);x<std::min(max_i,static_cast<int>(master.getSizeInCellsX()));++x){
        double wx,wy; master.mapToWorld(x,y,wx,wy);
        const double gx=std::floor((wx-info.origin.position.x)/info.resolution);
        const double gy=std::floor((wy-info.origin.position.y)/info.resolution);
        if(gx<0 || gy<0 || gx>=info.width || gy>=info.height) continue;
        const auto idx=static_cast<size_t>(gy)*info.width+static_cast<size_t>(gx);
        if(grid.data[idx]>=100) master.setCost(x,y,nav2_costmap_2d::LETHAL_OBSTACLE);
      }
    }
  }
};
}
PLUGINLIB_EXPORT_CLASS(hermes_semantic_costmap::SemanticLayer, nav2_costmap_2d::Layer)
