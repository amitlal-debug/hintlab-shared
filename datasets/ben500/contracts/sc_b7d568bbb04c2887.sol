 
pragma solidity ^0.8.0;

contract RewardManager {
    mapping(address => uint256) public rewards;

    function addReward(address user, uint256 amount) public {
        rewards[user] += amount;
    }

    function resetReward(address user) public {
        rewards[user] = 0;
    }
}