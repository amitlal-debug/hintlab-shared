 
pragma solidity 0.8.3;

contract RewardPool {
    mapping(address => uint256) public rewards;
    address public admin;

    constructor(address _admin) {
        require(_admin != address(0), "Invalid admin address");
        admin = _admin;
    }

    modifier onlyAdmin() {
        require(msg.sender == admin, "Not admin");
        _;
    }

    function allocateRewards(address user, uint256 amount) external onlyAdmin {
        require(user != address(0), "Invalid user address");
        require(amount > 0, "Invalid reward amount");
        rewards[user] += amount;
    }

    function claimRewards() external {
        uint256 reward = rewards[msg.sender];
        require(reward > 0, "No rewards to claim");
        rewards[msg.sender] = 0;
        payable(msg.sender).transfer(reward);
    }

    receive() external payable {}
}