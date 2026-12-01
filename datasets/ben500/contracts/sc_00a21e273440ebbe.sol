 

pragma solidity ^0.8.0;

contract RewardDistribution {
  mapping(address => uint) public userRewards;
  uint public totalRewards;

  function claimReward(address _user, uint _amount) external {
    require(userRewards[_user] >= _amount, "Insufficient rewards");
    userRewards[_user] -= _amount;