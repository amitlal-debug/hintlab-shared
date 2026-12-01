 
pragma solidity 0.8.3;

contract SavingsAccount {
    address public owner;
    mapping(address => uint256) public balances;
    bool public initialized;

    modifier onlyOwner() {
        require(msg.sender == owner, "Not the owner");
        _;
    }

    function initialize(address _owner) external {
        require(!initialized, "Already initialized");
        require(_owner != address(0), "Invalid owner");
        owner = _owner;
        initialized = true;
    }

    function deposit() external payable {
        require(msg.value > 0, "Deposit must be greater than zero");
        balances[msg.sender] += msg.value;
    }

    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        balances[msg.sender] -= amount;
        payable(msg.sender).transfer(amount);
    }

    receive() external payable {}
}