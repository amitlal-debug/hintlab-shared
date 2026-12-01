 
pragma solidity 0.8.3;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract TokenStaking {
    struct Stake {
        uint256 amount;
        uint256 timestamp;
    }

    address public admin;
    IERC20 public stakingToken;
    mapping(address => Stake) public stakes;

    modifier onlyAdmin() {
        require(msg.sender == admin, "Not admin");
        _;
    }

    constructor(address _admin, address _stakingToken) {
        require(_admin != address(0), "Invalid admin");
        require(_stakingToken != address(0), "Invalid token");
        admin = _admin;
        stakingToken = IERC20(_stakingToken);
    }

    function stakeTokens(uint256 amount) external {
        require(amount > 0, "Invalid amount");
        stakes[msg.sender] = Stake({ amount: amount, timestamp: block.timestamp });
        stakingToken.transferFrom(msg.sender, address(this), amount);
    }

    function withdrawStake() external {
        Stake storage userStake = stakes[msg.sender];
        require(userStake.amount > 0, "No stake found");
        stakingToken.transfer(msg.sender, userStake.amount);
        delete stakes[msg.sender];
    }
}